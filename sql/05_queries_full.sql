-- SQL 研习室 · 只读查询。请先完成 01、02、04 的初始化。

USE mysql_study_lab;

-- 1-01　查看用户列表　列出 users 表的所有字段，按 user_id 升序，只取前 10 行。

SELECT *
FROM users
ORDER BY user_id
LIMIT 10;

-- 1-02　精选用户字段　只查 user_id、user_name、city 三列，按 user_id 升序取前 10 行。

SELECT user_id, user_name, city
FROM users
ORDER BY user_id
LIMIT 10;

-- 1-03　金额最高的五单　列出 orders 表里 order_id 和 amount 两列，按金额从高到低，同额按 order_id 升序，取前 5 行。

SELECT order_id, amount
FROM orders
ORDER BY amount DESC, order_id
LIMIT 5;

-- 1-04　有多少座城市　users 表里一共出现了多少个不同的城市？（结果只返回一个数字）

SELECT COUNT(DISTINCT city) AS city_cnt
FROM users;

-- 1-05　统计注册渠道　users 表里一共出现了多少个不同的注册渠道？

SELECT COUNT(DISTINCT channel) AS channel_cnt
FROM users;

-- 1-06　筛选杭州用户　找出城市为 杭州 的全部用户，显示 user_id、user_name、register_date。

SELECT user_id, user_name, register_date
FROM users
WHERE city = '杭州'
ORDER BY user_id;

-- 1-07　广告带来的用户　找出注册渠道为 广告投放 的用户。

SELECT user_id, user_name, city, register_date
FROM users
WHERE channel = '广告投放'
ORDER BY register_date;

-- 1-08　日期起点　找出 2026-11-01 当天及之后注册的用户。

SELECT user_id, user_name, register_date
FROM users
WHERE register_date >= '2026-11-01'
ORDER BY register_date;

-- 1-09　大额订单　找出订单金额大于 400 的所有订单。

SELECT order_id, product, amount
FROM orders
WHERE amount > 400
ORDER BY amount DESC;

-- 1-10　闭区间筛选　找出金额在 100 到 300 之间（含两端）的订单。

SELECT order_id, product, amount
FROM orders
WHERE amount BETWEEN 100 AND 300
ORDER BY amount;

-- 1-11　取消订单排序　找出所有状态为 已取消 的订单，按金额从高到低排列。

SELECT order_id, product, amount
FROM orders
WHERE status = '已取消'
ORDER BY amount DESC;

-- 1-12　年卡明细　找出商品为 会员年卡 的全部订单。

SELECT order_id, user_id, amount, status, create_date
FROM orders
WHERE product = '会员年卡'
ORDER BY create_date;

-- 1-13　姓名模糊查找　找出用户名里包含「王」字的用户。

SELECT user_id, user_name, city
FROM users
WHERE user_name LIKE '%王%';

-- 1-14　同时满足两个条件　找出 已完成 且金额大于 400 的订单（两个条件同时满足）。

SELECT order_id, user_id, product, amount
FROM orders
WHERE status = '已完成'
  AND amount > 400
ORDER BY amount DESC;

-- 1-15　多个候选城市　找出城市是 无锡 或 苏州 的用户（用 IN 或 OR 都可以）。

SELECT user_id, user_name, city
FROM users
WHERE city IN ('无锡', '苏州');

-- 1-16　上半月注册用户　找出注册日期在 2026-10-01 到 2026-10-15 之间的用户。

SELECT user_id, user_name, register_date
FROM users
WHERE register_date BETWEEN '2026-10-01' AND '2026-10-15'
ORDER BY register_date;

-- 1-17　用户总数　users 表一共有多少行？

SELECT COUNT(*) AS n FROM users;

-- 1-18　订单总数　orders 表一共有多少行？

SELECT COUNT(*) AS n FROM orders;

-- 1-19　最早的三笔订单　找出下单日期最早的 3 笔订单。同日按 order_id 升序。

SELECT order_id, user_id, create_date
FROM orders
ORDER BY create_date, order_id
LIMIT 3;

-- 1-20　最高金额的订单　找出金额最高且并列时订单号最小的 1 笔订单，显示它的 order_id 和 amount。

SELECT order_id, amount
FROM orders
ORDER BY amount DESC, order_id
LIMIT 1;

-- 2-01　核对订单总量　orders 表一共有多少条订单？

SELECT COUNT(*) AS orders FROM orders;

-- 2-02　成交总额　所有 已完成 订单的金额总和（GMV）是多少？

SELECT ROUND(SUM(amount), 2) AS gmv
FROM orders
WHERE status = '已完成';

-- 2-03　客单价　已完成 订单的平均金额（客单价）是多少？保留 2 位小数。

SELECT ROUND(SUM(amount) / COUNT(*), 2) AS aov
FROM orders
WHERE status = '已完成';

-- 2-04　去重后的买家数　已完成 订单里，一共涉及多少个不同的下单用户？

SELECT COUNT(DISTINCT user_id) AS buyers
FROM orders
WHERE status = '已完成';

-- 2-05　金额的两个极值　orders 表里单笔订单的最高金额和最低金额分别是多少？

SELECT MAX(amount) AS max_amt, MIN(amount) AS min_amt
FROM orders;

-- 2-06　各状态订单数　每种订单状态各有多少条订单？（显示 status 和订单数）

SELECT status, COUNT(*) AS orders
FROM orders
GROUP BY status
ORDER BY orders DESC;

-- 2-07　城市分布　每个城市各有多少位用户？按人数从多到少排。

SELECT city, COUNT(*) AS users
FROM users
GROUP BY city
ORDER BY users DESC;

-- 2-08　渠道分布　每个注册渠道各有多少位用户？

SELECT channel, COUNT(*) AS users
FROM users
GROUP BY channel
ORDER BY users DESC;

-- 2-09　商品销量　每种商品各有多少条订单？

SELECT product, COUNT(*) AS orders
FROM orders
GROUP BY product
ORDER BY orders DESC;

-- 2-10　全站商品收入　每种商品的 GMV 是多少？（只统计 已完成）

SELECT product, ROUND(SUM(amount), 2) AS gmv
FROM orders
WHERE status = '已完成'
GROUP BY product
ORDER BY gmv DESC;

-- 2-11　城市收入排行　每个城市的 已完成 订单 GMV 是多少？按 GMV 从高到低排。

SELECT u.city, ROUND(SUM(o.amount), 2) AS gmv
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
GROUP BY u.city
ORDER BY gmv DESC;

-- 2-12　热销门槛　哪些商品的订单数大于 30 条？（显示商品名和订单数）

SELECT product, COUNT(*) AS orders
FROM orders
GROUP BY product
HAVING COUNT(*) > 30
ORDER BY orders DESC;

-- 2-13　高频买家　每个用户各有多少条 已完成 订单？只保留订单数 ≥ 3 的用户。

SELECT user_id, COUNT(*) AS orders
FROM orders
WHERE status = '已完成'
GROUP BY user_id
HAVING COUNT(*) >= 3
ORDER BY orders DESC;

-- 2-14　月度汇总　按月份统计 已完成 订单的数量和 GMV（月份用 DATE_FORMAT(create_date,'%Y-%m')）。

SELECT DATE_FORMAT(create_date, '%Y-%m') AS ym,
       COUNT(*)  AS orders,
       ROUND(SUM(amount), 2) AS gmv
FROM orders
WHERE status = '已完成'
GROUP BY ym
ORDER BY ym;

-- 2-15　退款中的金额占比　计算 已完成 订单的客单价，同时算出「退款中」订单的总金额，并回答：退款中的金额占已完成金额的百分之几？

SELECT (SELECT ROUND(AVG(amount), 2) FROM orders WHERE status = '已完成') AS aov,
       (SELECT ROUND(SUM(amount), 2) FROM orders WHERE status = '退款中') AS refunding_amt,
       ROUND(
         (SELECT SUM(amount) FROM orders WHERE status = '退款中') * 100 /
         (SELECT SUM(amount) FROM orders WHERE status = '已完成'), 2
       ) AS refunding_pct;

-- 3-01　补齐订单明细　查询订单明细，每一行显示 order_id、user_name、city、product、amount，按 order_id 升序取前 20 行。

SELECT o.order_id, u.user_name, u.city, o.product, o.amount
FROM orders o
JOIN users u ON u.user_id = o.user_id
ORDER BY o.order_id
LIMIT 20;

-- 3-02　杭州用户下单记录　查出 杭州 用户的全部订单（显示用户名、商品、金额、状态）。

SELECT u.user_name, o.product, o.amount, o.status
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE u.city = '杭州'
ORDER BY o.create_date;

-- 3-03　渠道收入　统计每个注册渠道的 已完成 订单 GMV，按 GMV 从高到低排。

SELECT u.channel,
       COUNT(o.order_id)            AS orders,
       ROUND(SUM(o.amount), 2)      AS gmv
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
GROUP BY u.channel
ORDER BY gmv DESC;

-- 3-04　城市经营概览　统计每个城市的 已完成 订单数、下单用户数和 GMV。

SELECT u.city,
       COUNT(DISTINCT o.user_id)   AS buyers,
       COUNT(o.order_id)           AS orders,
       ROUND(SUM(o.amount), 2)     AS gmv
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
GROUP BY u.city
ORDER BY gmv DESC;

-- 3-05　高价订单与买家　查出货品金额降序的前 10 笔 已完成 订单，带上用户名和城市。同额按 order_id 升序。

SELECT o.order_id, u.user_name, u.city, o.product, o.amount
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
ORDER BY o.amount DESC, o.order_id
LIMIT 10;

-- 3-06　没有订单的用户　找出「已注册但从未下过单」的用户。

SELECT u.user_id, u.user_name, u.city, u.register_date
FROM users u
LEFT JOIN orders o ON o.user_id = u.user_id
WHERE o.order_id IS NULL;

-- 3-07　退款用户去重　找出有 退款中 订单的用户（显示用户编号、用户名、城市，同一用户只出现一次）。

SELECT DISTINCT u.user_id, u.user_name, u.city
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '退款中'
ORDER BY u.user_id;

-- 3-08　各城市复购人数　统计每个城市的复购用户数（该城市里有效订单 ≥ 2 条的用户数）。

SELECT u.city, COUNT(*) AS repeat_buyers
FROM (
  SELECT user_id, COUNT(*) AS c
  FROM orders
  WHERE status = '已完成'
  GROUP BY user_id
  HAVING c >= 2
) t
JOIN users u ON u.user_id = t.user_id
GROUP BY u.city
ORDER BY repeat_buyers DESC;

-- 3-09　首次成交日期　查出每个用户的首次下单日期（只要 已完成 订单），显示 user_id、user_name、first_order_date。

SELECT o.user_id, u.user_name, MIN(o.create_date) AS first_order_date
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
GROUP BY o.user_id, u.user_name
ORDER BY first_order_date;

-- 3-10　收入最高的城市　哪个城市的 GMV 最高？显示城市和 GMV（只取第一名）。

SELECT u.city, ROUND(SUM(o.amount), 2) AS gmv
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
GROUP BY u.city
ORDER BY gmv DESC
LIMIT 1;

-- 3-11　杭州商品结构　统计 杭州 用户已完成订单里每种商品分别卖了多少单。

SELECT o.product, COUNT(*) AS orders
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE u.city = '杭州' AND o.status = '已完成'
GROUP BY o.product
ORDER BY orders DESC;

-- 3-12　高于客单价的订单　找出金额高于全站平均客单价的 已完成 订单，带上用户名，按金额降序。

SELECT o.order_id, u.user_name, o.product, o.amount
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
  AND o.amount > (SELECT AVG(amount) FROM orders WHERE status = '已完成')
ORDER BY o.amount DESC;

-- 4-01　缺失的奖金　列出奖金未知的员工 id、name。奖金为 0 代表已知。

SELECT id,name FROM staff WHERE bonus IS NULL;

-- 4-02　到手收入　返回每位员工 id 和 salary 加 bonus 的总额，缺失的奖金按 0 计算。

SELECT id,salary+IFNULL(bonus,0) AS income FROM staff;

-- 4-03　评分分层　输出 leads 的 id 和等级。缺失为「待评」，90 及以上为 A，70 及以上为 B，其余为 C。

SELECT id,CASE WHEN score IS NULL THEN '待评' WHEN score>=90 THEN 'A' WHEN score>=70 THEN 'B' ELSE 'C' END AS grade FROM leads;

-- 4-04　条件计数　每个部门输出 dept、总人数、已知奖金人数、奖金大于 0 的人数。

SELECT dept,COUNT(*),COUNT(bonus),SUM(CASE WHEN bonus>0 THEN 1 ELSE 0 END) FROM staff GROUP BY dept;

-- 4-05　零分母　返回每个 sku 及 price 除以 qty 的值，保留两位小数，零库存返回 NULL。

SELECT sku,ROUND(price/NULLIF(qty,0),2) FROM stock;

-- 4-06　去掉空白　返回 leads 的 id 和清理后的 city。去除两端空格，空串和 NULL 都填「未知」。

SELECT id,COALESCE(NULLIF(TRIM(city),''),'未知') FROM leads;

-- 4-07　状态透视　每种商品一行，输出 product、已完成金额、已取消金额、退款中金额。某状态无订单时填 0。

SELECT product,SUM(CASE WHEN status='已完成' THEN amount ELSE 0 END),SUM(CASE WHEN status='已取消' THEN amount ELSE 0 END),SUM(CASE WHEN status='退款中' THEN amount ELSE 0 END) FROM orders GROUP BY product;

-- 4-08　补全上限　返回员工 id 和奖金封顶 1000 元后的金额。未知奖金按 0。

SELECT id,LEAST(COALESCE(bonus,0),1000) FROM staff;

-- 5-01　统一邮箱　输出线索 id 和清洗后的邮箱，去掉首尾空格并转小写，排除空串和缺失。

SELECT id, LOWER(TRIM(email)) FROM leads WHERE TRIM(email)<>'';

-- 5-02　重复邮箱　列出清洗后出现两次及以上的有效邮箱及出现次数。

SELECT LOWER(TRIM(email)) AS mail,COUNT(*) FROM leads WHERE TRIM(email)<>'' GROUP BY LOWER(TRIM(email)) HAVING COUNT(*)>=2;

-- 5-03　渠道前缀　返回每条线索 id 和 source_code 第一个短横线之前的渠道代码。

SELECT id,SUBSTRING_INDEX(source_code,'-',1) FROM leads;

-- 5-04　批次尾号　输出 id 和 source_code 的最后一段，保留前导零。

SELECT id,SUBSTRING_INDEX(source_code,'-',-1) FROM leads;

-- 5-05　取姓氏　统计每个姓氏的人数。假设均为单字姓，返回姓氏、人数。

SELECT SUBSTRING(user_name,1,1),COUNT(*) FROM users GROUP BY SUBSTRING(user_name,1,1);

-- 5-06　姓名标签　每位用户输出 user_id 和「城市 · 姓名」格式的标签，中点两边各一个空格。

SELECT user_id,CONCAT(city,' · ',user_name) FROM users;

-- 5-07　中文长度　每件商品输出 product、字符数、UTF-8 字节数。

SELECT product,CHAR_LENGTH(product),LENGTH(product) FROM products;

-- 5-08　批量替换　只查询，不改表。展示线索 id 和将 source_code 中短横线全换成斜杠后的文本。

SELECT id,REPLACE(source_code,'-','/') FROM leads;

-- 5-09　匿名昵称　返回用户 id 和昵称，将每个用户名保留首字，之后统一接两个星号。

SELECT user_id,CONCAT(SUBSTRING(user_name,1,1),'**') FROM users;

-- 6-01　一个自然月　统计 2026 年 10 月所有订单数和金额，包含全部状态。使用日期范围。

SELECT COUNT(*),SUM(amount) FROM orders WHERE create_date>='2026-10-01' AND create_date<'2026-11-01';

-- 6-02　逐日成交　输出每天的成交日期、已完成单数、成交额，按日期升序。无成交日不用展示。

SELECT create_date,COUNT(*),SUM(amount) FROM orders WHERE status='已完成' GROUP BY create_date ORDER BY create_date;

-- 6-03　注册到首单　每位买家输出 user_id 与注册到首次完成订单间隔的天数。

SELECT u.user_id,DATEDIFF(MIN(o.create_date),u.register_date) FROM users u JOIN orders o ON u.user_id=o.user_id WHERE o.status='已完成' GROUP BY u.user_id,u.register_date;

-- 6-04　注册当日　输出注册当天有成交的去重用户编号。

SELECT DISTINCT u.user_id FROM users u JOIN orders o ON o.user_id=u.user_id WHERE o.status='已完成' AND o.create_date=u.register_date;

-- 6-05　每月新客　按注册月份升序，输出 YYYY-MM 和新注册人数。

SELECT DATE_FORMAT(register_date,'%Y-%m') AS ym,COUNT(*) FROM users GROUP BY ym ORDER BY ym;

-- 6-06　周末订单　统计所有周六、周日的已完成订单总数。

SELECT COUNT(*) FROM orders WHERE WEEKDAY(create_date)>=5 AND status='已完成';

-- 6-07　月底注册　输出注册日为该月最后一天的 user_id 和 register_date。

SELECT user_id,register_date FROM users WHERE register_date=LAST_DAY(register_date);

-- 6-08　近七天成交　以 2026-11-17 为最后一天，统计含当天最近 7 个自然日的已完成单数和总额。

SELECT COUNT(*),SUM(amount) FROM orders WHERE status='已完成' AND DATEDIFF('2026-11-17',create_date) BETWEEN 0 AND 6;

-- 7-01　上下级名单　返回员工 id、员工姓名、直属主管姓名，没有上级的员工也保留。

SELECT s.id,s.name,m.name FROM staff s LEFT JOIN staff m ON s.manager_id=m.id;

-- 7-02　有多少下属　每位员工输出 id、直属下属人数，包括零人。

SELECT m.id,COUNT(s.id) FROM staff m LEFT JOIN staff s ON s.manager_id=m.id GROUP BY m.id;

-- 7-03　从未售出的商品　列出没有任何已完成订单的商品名称。

SELECT p.product FROM products p LEFT JOIN orders o ON p.product=o.product AND o.status='已完成' WHERE o.order_id IS NULL;

-- 7-04　全量目录　返回目录中所有 product 和已完成销量，包括 0。

SELECT p.product,COUNT(o.order_id) FROM products p LEFT JOIN orders o ON o.product=p.product AND o.status='已完成' GROUP BY p.product;

-- 7-05　品类毛利　返回 category、已完成销售额、毛利。每笔商品数量按 1 算，毛利为实付减成本。

SELECT p.category,SUM(o.amount),SUM(o.amount-p.cost) FROM orders o JOIN products p ON p.product=o.product WHERE o.status='已完成' GROUP BY p.category;

-- 7-06　生成城市矩阵　生成所有用户城市与商品品类的不同组合，返回 city、category。

SELECT c.city,p.category FROM (SELECT DISTINCT city FROM users) c CROSS JOIN (SELECT DISTINCT category FROM products) p;

-- 7-07　合并城市　合并 users 和 leads 的所有不同城市。清理首尾空格，去掉 NULL 和空串。

SELECT city FROM users UNION SELECT TRIM(city) FROM leads WHERE TRIM(city)<>'';

-- 7-08　两套名单　分两列返回 users 的 user_name 与标签「用户」、staff 的 name 与标签「员工」。保留所有重名。

SELECT user_name,'用户' AS role_name FROM users UNION ALL SELECT name,'员工' FROM staff;

-- 8-01　高于部门均薪　输出工资严格高于本部门平均工资的员工 id、name、salary。

SELECT s.id,s.name,s.salary FROM staff s WHERE s.salary>(SELECT AVG(t.salary) FROM staff t WHERE t.dept=s.dept);

-- 8-02　并列最高薪　输出每个部门所有最高薪员工的 dept、id、salary。

SELECT dept,id,salary FROM staff s WHERE salary=(SELECT MAX(salary) FROM staff x WHERE x.dept=s.dept);

-- 8-03　从未成交　列出从没有已完成订单的用户编号和姓名。

SELECT u.user_id,u.user_name FROM users u WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.user_id=u.user_id AND o.status='已完成');

-- 8-04　买过两个品类　找出已完成订单同时包含会员和套餐的用户 id，每位一行。

SELECT o.user_id FROM orders o JOIN products p ON p.product=o.product WHERE o.status='已完成' GROUP BY o.user_id HAVING COUNT(DISTINCT p.category)=2;

-- 8-05　只退款未成交　返回有退款中订单且没有已完成订单的用户 id。

SELECT user_id FROM users u WHERE EXISTS(SELECT 1 FROM orders o WHERE o.user_id=u.user_id AND status='退款中') AND NOT EXISTS(SELECT 1 FROM orders o WHERE o.user_id=u.user_id AND status='已完成');

-- 8-06　超过买家均值　输出累计成交额高于所有买家平均累计成交额的 user_id 和成交额。

SELECT user_id,SUM(amount) AS gmv FROM orders WHERE status='已完成' GROUP BY user_id HAVING SUM(amount)>(SELECT AVG(g) FROM (SELECT SUM(amount) AS g FROM orders WHERE status='已完成' GROUP BY user_id) t);

-- 8-07　不带团队的人　找出不是任何人直属主管的员工 id、name。

SELECT id,name FROM staff s WHERE NOT EXISTS (SELECT 1 FROM staff t WHERE t.manager_id=s.id);

-- 8-08　每人最近一次订单　每个下过单的用户输出 user_id、order_id、create_date，含所有状态。同日选订单号最大的一笔。

SELECT user_id,order_id,create_date FROM orders o WHERE order_id=(SELECT order_id FROM orders k WHERE k.user_id=o.user_id ORDER BY create_date DESC,order_id DESC LIMIT 1);

-- 9-01　买家分层　输出已完成订单数以及对应买家人数，按单数升序，排除零单。

WITH b AS (SELECT user_id,COUNT(*) AS n FROM orders WHERE status='已完成' GROUP BY user_id) SELECT n,COUNT(*) FROM b GROUP BY n ORDER BY n;

-- 9-02　复用成交明细　输出累计成交额最高的全部用户 id、累计成交额。保留并列。

WITH b AS (SELECT user_id,SUM(amount) AS g FROM orders WHERE status='已完成' GROUP BY user_id) SELECT user_id,g FROM b WHERE g=(SELECT MAX(g) FROM b);

-- 9-03　两个指标对账　返回全部已完成订单总额、按城市汇总后再相加的总额。

WITH paid AS (SELECT * FROM orders WHERE status='已完成'), c AS (SELECT u.city,SUM(p.amount) AS g FROM paid p JOIN users u ON p.user_id=u.user_id GROUP BY u.city) SELECT (SELECT SUM(amount) FROM paid),SUM(g) FROM c;

-- 9-04　生成序列　从 1 递增到 12，输出一列整数，升序。

WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM seq WHERE n<12) SELECT n FROM seq ORDER BY n;

-- 9-05　填补空档　按 1 到 7 升序输出 2026 年 10 月前七天的日号与当日成交单数，零单也展示。

WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM seq WHERE n<7) SELECT n,COUNT(o.order_id) FROM seq LEFT JOIN orders o ON DAY(o.create_date)=n AND MONTH(o.create_date)=10 AND o.status='已完成' GROUP BY n ORDER BY n;

-- 9-06　组织层级　输出所有员工 id、所在层级，最高主管的层级为 0。

WITH RECURSIVE org(id,lvl) AS (SELECT id,0 FROM staff WHERE manager_id IS NULL UNION ALL SELECT s.id,t.lvl+1 FROM staff s JOIN org t ON s.manager_id=t.id) SELECT id,lvl FROM org;

-- 9-07　间接下属　列出 2 号主管的所有直接和间接下属 id，排除本人。

WITH RECURSIVE team(id) AS (SELECT id FROM staff WHERE manager_id=2 UNION ALL SELECT s.id FROM staff s JOIN team t ON s.manager_id=t.id) SELECT id FROM team;

-- 10-01　工资连续排名　返回 id、dept、salary 及部门内工资降序的连续排名，同薪同名次。

SELECT id,dept,salary,DENSE_RANK() OVER(PARTITION BY dept ORDER BY salary DESC) AS rk FROM staff;

-- 10-02　第二档工资　返回每个部门第二高工资档的所有员工 dept、id、salary。

WITH r AS (SELECT *,DENSE_RANK() OVER(PARTITION BY dept ORDER BY salary DESC) AS rk FROM staff) SELECT dept,id,salary FROM r WHERE rk=2;

-- 10-03　各部门前两人　每个部门最多两人，返回 dept、id、salary，工资越高越优先，同薪取 id 小者。

WITH r AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY dept ORDER BY salary DESC,id) AS rn FROM staff) SELECT dept,id,salary FROM r WHERE rn<=2;

-- 10-04　薪资偏差　输出 id、salary、工资减本部门平均工资的差，差值保留两位小数。

SELECT id,salary,ROUND(salary-AVG(salary) OVER(PARTITION BY dept),2) FROM staff;

-- 10-05　累计成交额　按成交日升序展示日期、当天成交额、截至当天的累计成交额。

WITH d AS (SELECT create_date AS dt,SUM(amount) AS g FROM orders WHERE status='已完成' GROUP BY create_date) SELECT dt,g,SUM(g) OVER(ORDER BY dt ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) FROM d ORDER BY dt;

-- 10-06　相邻订单间隔　每笔已完成订单输出 order_id、user_id、与该用户上笔成交的间隔天数，首笔为 NULL。同日按订单号升序。

SELECT order_id,user_id,DATEDIFF(create_date,LAG(create_date) OVER(PARTITION BY user_id ORDER BY create_date,order_id)) FROM orders WHERE status='已完成';

-- 10-07　下一次购买　每笔已完成订单输出 order_id 和同一买家下一笔成交日期，最后一次返回 NULL。同日按订单号升序。

SELECT order_id,LEAD(create_date) OVER(PARTITION BY user_id ORDER BY create_date,order_id) FROM orders WHERE status='已完成';

-- 10-08　三期移动均值　按日期升序输出成交日和最近三个有成交日的日成交额均值，含当天，不足三天取已有天数，保留两位。

WITH d AS (SELECT create_date AS dt,SUM(amount) AS g FROM orders WHERE status='已完成' GROUP BY create_date) SELECT dt,ROUND(AVG(g) OVER(ORDER BY dt ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),2) FROM d ORDER BY dt;

-- 10-09　品类内贡献　输出 category、product 和其成交额占本品类成交总额的百分数，保留两位，仅列成交商品。

SELECT p.category,p.product,ROUND(SUM(o.amount)*100.0/SUM(SUM(o.amount)) OVER(PARTITION BY p.category),2) FROM products p JOIN orders o ON o.product=p.product WHERE o.status='已完成' GROUP BY p.category,p.product;

-- 11-01　读取套餐　输出 user_id 和不带引号的 plan 字符串。

SELECT user_id,JSON_UNQUOTE(JSON_EXTRACT(info,'$.plan')) FROM profiles;

-- 11-02　读取嵌套设置　返回 user_id 和 prefs 下的 theme，缺失时填 default。

SELECT user_id,COALESCE(JSON_UNQUOTE(JSON_EXTRACT(info,'$.prefs.theme')),'default') FROM profiles;

-- 11-03　取第一个标签　列出 user_id 和第一个标签文本，没有标签时为 NULL。

SELECT user_id,JSON_UNQUOTE(JSON_EXTRACT(info,'$.tags[0]')) FROM profiles;

-- 11-04　多标签用户　返回有至少两个标签的 user_id 及标签个数。

SELECT user_id,JSON_LENGTH(info,'$.tags') FROM profiles WHERE JSON_LENGTH(info,'$.tags')>=2;

-- 11-05　活跃会员　返回 days 数值至少为 30 的 user_id。

SELECT user_id FROM profiles WHERE JSON_EXTRACT(info,'$.days')>=30;

-- 11-06　关联档案　输出 plan 为 pro 的用户编号、姓名、城市。

SELECT u.user_id,u.user_name,u.city FROM users u JOIN profiles p ON u.user_id=p.user_id WHERE JSON_UNQUOTE(JSON_EXTRACT(p.info,'$.plan'))='pro';

-- 14-01　最近注册的 20 位用户　最近注册的 20 位用户，返回用户表五列。日期降序，同日按编号升序。

SELECT user_id, user_name, city, channel, register_date
FROM users
ORDER BY register_date DESC, user_id
LIMIT 20;

-- 14-02　杭州的全部用户　杭州用户的编号、姓名、渠道、注册日期，按注册日期升序。

SELECT user_id, user_name, channel, register_date
FROM users
WHERE city = '杭州'
ORDER BY register_date;

-- 14-03　11 月通过广告投放进来的用户　2026 年 11 月广告投放注册的用户编号、姓名、城市、日期，按注册日期升序。

SELECT user_id, user_name, city, register_date
FROM users
WHERE channel = '广告投放'
  AND register_date >= '2026-11-01' AND register_date < '2026-12-01'
ORDER BY register_date;

-- 14-04　金额在 300–800 元之间的订单　金额在 300 到 800 之间的订单号、用户编号、商品、金额、日期。

SELECT order_id, user_id, product, amount, create_date
FROM orders
WHERE amount BETWEEN 300 AND 800
ORDER BY amount DESC;

-- 14-05　金额最高的 10 笔订单　所有状态中金额最高的 10 笔订单，输出 orders 全部字段，金额降序，同额按订单号升序。

SELECT order_id, user_id, product, amount, status, create_date
FROM orders
ORDER BY amount DESC, order_id
LIMIT 10;

-- 14-06　全站核心指标（有效订单口径）　一行输出已完成订单数、GMV、客单价和去重买家数。

SELECT COUNT(*)                      AS valid_orders,
       ROUND(SUM(amount), 2)         AS gmv,
       ROUND(AVG(amount), 2)         AS avg_order_value,
       COUNT(DISTINCT user_id)       AS buyers
FROM orders
WHERE status = '已完成';

-- 14-07　按订单状态统计　返回各状态、订单数、总金额，按数量降序。

SELECT status,
       COUNT(*)              AS orders,
       ROUND(SUM(amount), 2) AS amount
FROM orders
GROUP BY status
ORDER BY orders DESC;

-- 14-08　按城市统计有效订单与 GMV　城市、成交买家数、已完成单数、GMV，按 GMV 降序。

SELECT u.city,
       COUNT(DISTINCT o.user_id)     AS buyers,
       COUNT(o.order_id)             AS orders,
       ROUND(SUM(o.amount), 2)       AS gmv
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
GROUP BY u.city
ORDER BY gmv DESC;

-- 14-09　按注册渠道统计，只看订单数 ≥ 5 的渠道　对已完成订单至少 5 笔的渠道，返回渠道、成交单数、GMV、客单价，按 GMV 降序。

SELECT u.channel,
       COUNT(o.order_id)             AS orders,
       ROUND(SUM(o.amount), 2)       AS gmv,
       ROUND(SUM(o.amount) / COUNT(o.order_id), 2) AS aov
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
GROUP BY u.channel
HAVING COUNT(o.order_id) >= 5
ORDER BY gmv DESC;

-- 14-10　按商品统计销量、买家数与 GMV　各成交商品、成交单数、买家数、GMV，按 GMV 降序。

SELECT product,
       COUNT(*)                  AS orders,
       COUNT(DISTINCT user_id)   AS buyers,
       ROUND(SUM(amount), 2)     AS gmv
FROM orders
WHERE status = '已完成'
GROUP BY product
ORDER BY gmv DESC;

-- 14-11　按月统计有效订单与 GMV　按月升序输出 YYYY-MM、成交单数和 GMV。

SELECT DATE_FORMAT(create_date, '%Y-%m') AS ym,
       COUNT(*)                          AS orders,
       ROUND(SUM(amount), 2)             AS gmv
FROM orders
WHERE status = '已完成'
GROUP BY ym
ORDER BY ym;

-- 14-12　订单明细（带用户名与城市）　按订单日期、订单号均升序展示前 30 笔订单号、姓名、城市、商品、金额、状态和日期。

SELECT o.order_id, u.user_name, u.city, o.product,
       o.amount, o.status, o.create_date
FROM orders o
JOIN users u ON u.user_id = o.user_id
ORDER BY o.create_date, o.order_id
LIMIT 30;

-- 14-13　城市 × 商品交叉　列出有成交的城市与商品组合、成交单数和 GMV。

SELECT u.city,
       o.product,
       COUNT(*)              AS orders,
       ROUND(SUM(o.amount), 2) AS gmv
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
GROUP BY u.city, o.product
ORDER BY u.city, orders DESC;

-- 14-14　已注册但从未下单的用户（缺失识别）　返回没有任何订单的用户全部字段。

SELECT u.user_id, u.user_name, u.city, u.channel, u.register_date
FROM users u
LEFT JOIN orders o ON o.user_id = u.user_id
WHERE o.order_id IS NULL
ORDER BY u.register_date;

-- 14-15　有退款中订单的用户　返回有退款中订单的用户编号、姓名和城市，每人只出现一次。

SELECT DISTINCT u.user_id, u.user_name, u.city
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '退款中'
ORDER BY u.user_id;

-- 14-16　各城市的复购用户数（有效订单 ≥ 2 次）　返回每个有复购买家的城市与复购买家人数，成交至少两次视为复购。

SELECT u.city,
       COUNT(*) AS repeat_buyers
FROM (
  SELECT user_id, COUNT(*) AS c
  FROM orders
  WHERE status = '已完成'
  GROUP BY user_id
  HAVING c >= 2
) t
JOIN users u ON u.user_id = t.user_id
GROUP BY u.city
ORDER BY repeat_buyers DESC;

-- 14-17　金额高于平均客单价的订单　金额高于已完成订单均值的成交订单号、用户编号、商品、金额。

SELECT order_id, user_id, product, amount
FROM orders
WHERE status = '已完成'
  AND amount > (SELECT AVG(amount) FROM orders WHERE status = '已完成')
ORDER BY amount DESC;

-- 14-18　每个用户的首次下单日期　有成交用户的编号、首次成交日期与成交单数。

SELECT user_id,
       MIN(create_date) AS first_order_date,
       COUNT(*)         AS valid_orders
FROM orders
WHERE status = '已完成'
GROUP BY user_id
ORDER BY first_order_date;

-- 14-19　每个用户的下单序号（组内排名）　成交明细输出用户编号、订单号、日期、金额和用户内购买序号，按日期与订单号升序编号。

SELECT user_id, order_id, create_date, amount,
       ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY create_date, order_id) AS rn
FROM orders
WHERE status = '已完成'
ORDER BY user_id, rn;

-- 14-20　每个城市 GMV 排名前 2 的用户　各城市买家 GMV 排名不大于 2 的城市、姓名、GMV、名次，并列跳号。

SELECT city, user_name, gmv, rk
FROM (
  SELECT u.city, u.user_name,
         ROUND(SUM(o.amount), 2) AS gmv,
         RANK() OVER (PARTITION BY u.city ORDER BY SUM(o.amount) DESC) AS rk
  FROM orders o
  JOIN users u ON u.user_id = o.user_id
  WHERE o.status = '已完成'
  GROUP BY u.city, u.user_id, u.user_name
) t
WHERE rk <= 2
ORDER BY city, rk;

-- 14-21　按日累计 GMV　按日升序列出成交日期、日 GMV 和累计 GMV。

SELECT create_date,
       ROUND(SUM(amount), 2)                    AS day_gmv,
       ROUND(SUM(SUM(amount)) OVER (ORDER BY create_date), 2) AS cum_gmv
FROM orders
WHERE status = '已完成'
GROUP BY create_date
ORDER BY create_date;

-- 14-22　各商品 GMV 占总额的比例　成交商品、GMV、占全站 GMV 的百分数，按 GMV 降序。

SELECT product,
       ROUND(SUM(amount), 2) AS gmv,
       ROUND(SUM(amount) * 100 / SUM(SUM(amount)) OVER (), 2) AS pct_of_total
FROM orders
WHERE status = '已完成'
GROUP BY product
ORDER BY gmv DESC;

-- 14-23　注册次日下单留存　输出已满 1 天的用户数、次日成交人数、次日下单留存百分数。

SELECT COUNT(DISTINCT u.user_id) AS eligible,
       COUNT(DISTINCT o.user_id) AS active_users,
       ROUND(COUNT(DISTINCT o.user_id) * 100.0 / COUNT(DISTINCT u.user_id), 2) AS pct
FROM users u
LEFT JOIN orders o ON u.user_id = o.user_id
 AND o.status = '已完成' AND DATEDIFF(o.create_date, u.register_date) = 1
WHERE u.register_date <= '2026-11-16';

-- 14-24　注册后第 7 天的下单留存　输出已满 7 天的用户数、第 7 天成交人数、第 7 天下单留存百分数。

SELECT COUNT(DISTINCT u.user_id) AS eligible,
       COUNT(DISTINCT o.user_id) AS active_users,
       ROUND(COUNT(DISTINCT o.user_id) * 100.0 / COUNT(DISTINCT u.user_id), 2) AS pct
FROM users u
LEFT JOIN orders o ON u.user_id = o.user_id
 AND o.status = '已完成' AND DATEDIFF(o.create_date, u.register_date) = 7
WHERE u.register_date <= '2026-11-10';

-- 14-25　注册 → 首单 转化率　输出注册人数、成交人数、注册到成交的转化百分数。

SELECT (SELECT COUNT(*) FROM users)                          AS registered,
       COUNT(DISTINCT o.user_id)                            AS converted,
       ROUND(COUNT(DISTINCT o.user_id) * 100
             / (SELECT COUNT(*) FROM users), 2)              AS conversion_pct
FROM orders o
WHERE o.status = '已完成';

-- 14-26　首单 → 复购 转化率　输出成交买家数、复购买家数、复购买家占比百分数。

WITH per_user AS (
  SELECT user_id, COUNT(*) AS n
  FROM orders
  WHERE status = '已完成'
  GROUP BY user_id
)
SELECT SUM(n >= 1)                        AS buyers,
       SUM(n >= 2)                        AS repeat_buyers,
       ROUND(SUM(n >= 2) * 100 / SUM(n >= 1), 2) AS repeat_pct
FROM per_user;

-- 14-27　各渠道第 7 天的下单留存　按渠道输出渠道、已满 7 天的注册人数、第 7 天成交人数、下单留存百分数。

SELECT u.channel, COUNT(DISTINCT u.user_id) AS eligible,
       COUNT(DISTINCT o.user_id) AS active_users,
       ROUND(COUNT(DISTINCT o.user_id) * 100.0 / COUNT(DISTINCT u.user_id), 2) AS pct
FROM users u
LEFT JOIN orders o ON u.user_id = o.user_id
 AND o.status = '已完成' AND DATEDIFF(o.create_date, u.register_date) = 7
WHERE u.register_date <= '2026-11-10'
GROUP BY u.channel
ORDER BY pct DESC;

-- 20-01　校验时间线　用一行返回订单总数、找不到用户的订单数、下单早于注册的订单数。

SELECT COUNT(*),SUM(CASE WHEN u.user_id IS NULL THEN 1 ELSE 0 END),SUM(CASE WHEN o.create_date<u.register_date THEN 1 ELSE 0 END) FROM orders o LEFT JOIN users u ON o.user_id=u.user_id;

-- 20-02　渠道成交漏斗　按注册人数降序，返回渠道、注册人数、至少成交一次的人数、至少成交两次的人数。

WITH x AS (SELECT user_id,COUNT(*) AS n FROM orders WHERE status='已完成' GROUP BY user_id) SELECT u.channel,COUNT(*),COUNT(x.user_id),SUM(CASE WHEN x.n>=2 THEN 1 ELSE 0 END) FROM users u LEFT JOIN x ON x.user_id=u.user_id GROUP BY u.channel ORDER BY COUNT(*) DESC;

-- 20-03　首单商品　输出首笔成交的商品名和对应买家数。每人只算一次，同日取订单号最小者。

WITH r AS (SELECT product,ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY create_date,order_id) AS rn FROM orders WHERE status='已完成') SELECT product,COUNT(*) FROM r WHERE rn=1 GROUP BY product;

-- 20-04　第二单间隔　每位复购买家返回用户编号、首单到第二笔成交的间隔天数。同日按订单号升序。

WITH r AS (SELECT user_id,ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY create_date,order_id) AS rn,DATEDIFF(create_date,LAG(create_date) OVER(PARTITION BY user_id ORDER BY create_date,order_id)) AS gap_days FROM orders WHERE status='已完成') SELECT user_id,gap_days FROM r WHERE rn=2;

-- 20-05　同期群分析　注册至 11 月 10 日的用户按注册月升序，输出 YYYY-MM、人数、注册后第 7 天有成交的人数和对应百分数，保留两位。

SELECT DATE_FORMAT(u.register_date,'%Y-%m') AS ym,COUNT(DISTINCT u.user_id),COUNT(DISTINCT o.user_id),ROUND(100.0*COUNT(DISTINCT o.user_id)/COUNT(DISTINCT u.user_id),2) FROM users u LEFT JOIN orders o ON o.user_id=u.user_id AND o.status='已完成' AND DATEDIFF(o.create_date,u.register_date)=7 WHERE u.register_date<='2026-11-10' GROUP BY ym ORDER BY ym;

-- 20-06　利润贡献　只看有成交的商品，按毛利降序输出商品名、成交额、成本总额、毛利、毛利率百分数，保留两位。

SELECT o.product,SUM(o.amount),SUM(p.cost),SUM(o.amount-p.cost) AS profit,ROUND(SUM(o.amount-p.cost)*100.0/SUM(o.amount),2) FROM orders o JOIN products p ON p.product=o.product WHERE o.status='已完成' GROUP BY o.product ORDER BY profit DESC;

-- 20-07　跨月复购　返回 2026 年 10 月、11 月都有成交的用户编号与这两个月合计成交额。

SELECT user_id,SUM(amount) FROM orders WHERE status='已完成' AND create_date>='2026-10-01' AND create_date<'2026-12-01' GROUP BY user_id HAVING COUNT(DISTINCT MONTH(create_date))=2;

-- 20-08　客户价值表　每位成交买家输出用户编号、距截止日的最近成交天数、累计成交次数、累计成交额。

SELECT user_id,DATEDIFF('2026-11-17',MAX(create_date)),COUNT(*),SUM(amount) FROM orders WHERE status='已完成' GROUP BY user_id;
