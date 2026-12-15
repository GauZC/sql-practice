# MySQL 实机实验

以下实验面向本机独立 MySQL 8.4 练习实例。用 mysql 命令行客户端逐步执行。请勿在生产库实验。离线网页不执行这些 MySQL 专属指令。

## 01　确认会话并准备七张表

从增强版根目录打开终端，使用自己的本机 MySQL 账号登录。示例中端口可按本机配置替换。

```text
mysql -h 127.0.0.1 -P 3306 -u root -p --default-character-set=utf8mb4
```

```sql
SELECT VERSION(), DATABASE(), @@sql_mode, @@transaction_isolation;
SHOW DATABASES;
```

如果已经运行过初始化脚本，跳过下面四行。否则仅在没有同名数据库时，按行执行，任何一步报错先停下检查。source 在 mysql 客户端输入，每行回车结束。

```text
source sql/01_schema.sql
USE mysql_study_lab;
source sql/02_seed.sql
source sql/04_lab.sql
```

```sql
USE mysql_study_lab;
SHOW TABLES;
SHOW CREATE TABLE orders;
SELECT COUNT(*),COUNT(DISTINCT user_id) FROM orders;
```

应看到 7 张表，最后两项分别为 210 和 60。把上句加上已完成状态条件，预期为 146 和 57。观察为什么光看订单总数无法得出买家数。

## 02　认识字符编码和排序规则

```sql
SELECT CHAR_LENGTH(_utf8mb4'杭州'),LENGTH(_utf8mb4'杭州');
SELECT _utf8mb4'A' COLLATE utf8mb4_0900_ai_ci = _utf8mb4'a' AS insensitive,
       _utf8mb4'A' COLLATE utf8mb4_0900_as_cs = _utf8mb4'a' AS sensitive;
SHOW FULL COLUMNS FROM leads;
```

预期字符数 2，字节数 6。第二个查询的两列应为 1 和 0。思考为什么同一列建立唯一索引时，排序规则会影响哪些值被视为重复。
[官方字符集手册](https://dev.mysql.com/doc/refman/8.4/en/charset.html)

## 03　用 JSON_TABLE 展开数组

```sql
SELECT p.user_id, j.pos, j.tag
FROM profiles AS p
JOIN JSON_TABLE(
  p.info, '$.tags[*]' COLUMNS (
    pos FOR ORDINALITY,
    tag VARCHAR(32) PATH '$'
  )
) AS j ON TRUE
ORDER BY p.user_id, j.pos;
```

先数每个用户的标签个数，再核对展开后应有 8 行。把 JOIN 改为 LEFT JOIN，观察空数组所在的用户如何出现。此时用 COUNT(j.tag) 才能得到零个标签。
[官方 JSON_TABLE 手册](https://dev.mysql.com/doc/refman/8.4/en/json-table-functions.html)

## 04　索引与计划对照

在新会话里创建一张临时副本，断开连接会清理它。所有索引实验都针对该副本。

```sql
CREATE TEMPORARY TABLE plan_lab LIKE orders;
INSERT INTO plan_lab SELECT * FROM orders;
SHOW INDEX FROM plan_lab;
EXPLAIN SELECT order_id, create_date FROM plan_lab
WHERE user_id=7 AND create_date>='2026-11-01' ORDER BY create_date;
CREATE INDEX idx_buyer_date ON plan_lab(user_id,create_date);
EXPLAIN SELECT order_id, create_date FROM plan_lab
WHERE user_id=7 AND create_date>='2026-11-01' ORDER BY create_date;
EXPLAIN ANALYZE SELECT order_id,create_date FROM plan_lab
WHERE user_id=7 AND create_date>='2026-11-01' ORDER BY create_date;
```

记录前后选择的 key、估算 rows、额外排序与实测返回行数。再把 WHERE 改成只按日期筛选。小表未必选择新索引，先观察再解释。EXPLAIN ANALYZE 会实际运行查询。
[官方执行计划说明](https://dev.mysql.com/doc/refman/8.4/en/explain.html) · [联合索引](https://dev.mysql.com/doc/refman/8.4/en/multiple-column-indexes.html)

## 05　约束、事务与回滚

```sql
CREATE TEMPORARY TABLE balance_lab (
  id INT PRIMARY KEY,
  balance DECIMAL(10,2) NOT NULL CHECK(balance >= 0)
) ENGINE=InnoDB;
INSERT INTO balance_lab VALUES (1,100),(2,50);
START TRANSACTION;
UPDATE balance_lab SET balance=balance-20 WHERE id=1;
UPDATE balance_lab SET balance=balance+20 WHERE id=2;
SAVEPOINT after_transfer;
UPDATE balance_lab SET balance=0 WHERE id=2;
ROLLBACK TO SAVEPOINT after_transfer;
SELECT * FROM balance_lab ORDER BY id;
SELECT SUM(balance) FROM balance_lab;
ROLLBACK;
SELECT * FROM balance_lab ORDER BY id;
```

保存点回滚后的两行是 80 和 70，和为 150。最终回滚后应恢复成 100 和 50。把建表和事务操作分开，普通持久表的许多 DDL 会隐式提交。
[官方隐式提交说明](https://dev.mysql.com/doc/refman/8.4/en/implicit-commit.html)

## 06　两个连接观察加锁读

两个 mysql 窗口都先执行 `USE mysql_study_lab;`。只在练习库进行此实验。

1. A 执行 `START TRANSACTION;` 及 `SELECT qty FROM stock WHERE sku=1 FOR UPDATE;`，保持会话。
2. B 执行 `START TRANSACTION;`，接着执行 `UPDATE stock SET qty=qty+1 WHERE sku=1;`。观察语句等待。
3. A 尽快执行 `ROLLBACK;`。B 的更新返回后在 B 中查询数量，随后也执行 `ROLLBACK;`。若先出现等待超时，也在 B 中回滚。
4. 再次查询。初始数据的数量应为 25。比较普通 SELECT 与 FOR UPDATE 的行为。

[官方隔离级别说明](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)

## 07　参数化存储过程

在具备创建过程权限的独立练习库运行一次。若已存在同名过程，跳过创建，先检查定义。过程会保留在练习库中。

```sql
DELIMITER //
CREATE PROCEDURE lab_buyer_stats(IN uid INT)
BEGIN
  SELECT COUNT(*) AS paid_orders, COALESCE(SUM(amount),0) AS gmv
  FROM orders WHERE user_id=uid AND status='已完成';
END//
DELIMITER ;
CALL lab_buyer_stats(7);
CALL lab_buyer_stats(20);
```

20 号用户没有有效订单，预期两个结果都为 0。去掉 COALESCE 再思考空集 SUM 的值。DELIMITER 交给 mysql 客户端处理。
[官方存储对象说明](https://dev.mysql.com/doc/refman/8.4/en/stored-objects.html)

## 08　业务报表的独立核对

第 20 课第 5 题统计注册后第 7 天仍有成交的用户。用 EXISTS 从用户视角交叉核对，避免多单重复计人。

```sql
SELECT COUNT(*) AS eligible,
       SUM(EXISTS (
         SELECT 1 FROM orders o
         WHERE o.user_id=u.user_id AND o.status='已完成'
           AND o.create_date=DATE_ADD(u.register_date,INTERVAL 7 DAY)
       )) AS retained
FROM users u
WHERE u.register_date<=DATE_SUB('2026-11-17',INTERVAL 7 DAY);
```

预期 54 人符合观察条件，10 人命中。按渠道拆分后人数可相加，百分比需要用各渠道分母加权。再试将日期改为注册日起到第 7 天的范围，解释这两种口径的区别。
[官方日期函数说明](https://dev.mysql.com/doc/refman/8.4/en/date-and-time-functions.html)
