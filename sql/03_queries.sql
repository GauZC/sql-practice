-- ============================================================
-- 03_queries.sql　27 条分析查询
-- 数据库：practice（MySQL 8.0+ / 9.x）
--
-- 分组：
--   A 基础查询与筛选       Q01 – Q05
--   B 聚合与分组           Q06 – Q11
--   C 多表 JOIN            Q12 – Q16
--   D 子查询与窗口函数      Q17 – Q22
--   E 留存与转化漏斗        Q23 – Q27
--
-- 每条查询前的注释说明「要回答什么业务问题」和「口径上要注意什么」。
-- 指标口径统一见 README.md 的「指标口径」一节。
-- ============================================================

USE practice;

-- ============================================================
-- A. 基础查询与筛选
-- ============================================================

-- Q01　最近注册的 20 位用户
-- 用途：了解最新一批用户的来源渠道构成。
SELECT user_id, user_name, city, channel, register_date
FROM users
ORDER BY register_date DESC, user_id
LIMIT 20;

-- Q02　杭州的全部用户
-- 用途：单城市拉取，验证数据分布是否合理。
SELECT user_id, user_name, channel, register_date
FROM users
WHERE city = '杭州'
ORDER BY register_date;

-- Q03　11 月通过广告投放进来的用户
-- 口径：日期用 >= '2026-11-01' 而不是按月函数，能走 register_date 索引。
SELECT user_id, user_name, city, register_date
FROM users
WHERE channel = '广告投放'
  AND register_date >= '2026-11-01'
ORDER BY register_date;

-- Q04　金额在 300–800 元之间的订单
-- 用途：定位中间价格带的成交情况。
SELECT order_id, user_id, product, amount, create_date
FROM orders
WHERE amount BETWEEN 300 AND 800
ORDER BY amount DESC;

-- Q05　金额最高的 10 笔订单
SELECT order_id, user_id, product, amount, status, create_date
FROM orders
ORDER BY amount DESC
LIMIT 10;

-- ============================================================
-- B. 聚合与分组
-- ============================================================

-- Q06　全站核心指标（有效订单口径）
-- 口径：只统计 status='已完成'；客单价 = GMV / 有效订单数，
--       分母不能换成成交用户数，否则含义完全不同。
SELECT COUNT(*)                      AS valid_orders,
       ROUND(SUM(amount), 2)         AS gmv,
       ROUND(AVG(amount), 2)         AS avg_order_value,
       COUNT(DISTINCT user_id)       AS buyers
FROM orders
WHERE status = '已完成';

-- Q07　按订单状态统计
-- 用途：看已取消 / 退款中占比，判断数据质量与业务健康度。
SELECT status,
       COUNT(*)              AS orders,
       ROUND(SUM(amount), 2) AS amount
FROM orders
GROUP BY status
ORDER BY orders DESC;

-- Q08　按城市统计有效订单与 GMV
-- 注意：COUNT(DISTINCT o.user_id) 才是下单用户数，用 COUNT(o.order_id) 会重复计数。
SELECT u.city,
       COUNT(DISTINCT o.user_id)     AS buyers,
       COUNT(o.order_id)             AS orders,
       ROUND(SUM(o.amount), 2)       AS gmv
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
GROUP BY u.city
ORDER BY gmv DESC;

-- Q09　按注册渠道统计，只看订单数 ≥ 5 的渠道
-- HAVING 用来过滤小样本，避免把 1–2 单的极端值当成结论。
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

-- Q10　按商品统计销量、买家数与 GMV
SELECT product,
       COUNT(*)                  AS orders,
       COUNT(DISTINCT user_id)   AS buyers,
       ROUND(SUM(amount), 2)     AS gmv
FROM orders
WHERE status = '已完成'
GROUP BY product
ORDER BY gmv DESC;

-- Q11　按月统计有效订单与 GMV
SELECT DATE_FORMAT(create_date, '%Y-%m') AS ym,
       COUNT(*)                          AS orders,
       ROUND(SUM(amount), 2)             AS gmv
FROM orders
WHERE status = '已完成'
GROUP BY ym
ORDER BY ym;

-- ============================================================
-- C. 多表 JOIN
-- ============================================================

-- Q12　订单明细（带用户名与城市）
-- 用途：最常用的明细视图，后续核对与导出口径都基于它。
SELECT o.order_id, u.user_name, u.city, o.product,
       o.amount, o.status, o.create_date
FROM orders o
JOIN users u ON u.user_id = o.user_id
ORDER BY o.create_date, o.order_id
LIMIT 30;

-- Q13　城市 × 商品交叉
SELECT u.city,
       o.product,
       COUNT(*)              AS orders,
       ROUND(SUM(o.amount), 2) AS gmv
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '已完成'
GROUP BY u.city, o.product
ORDER BY u.city, orders DESC;

-- Q14　已注册但从未下单的用户（缺失识别）
-- 口径：LEFT JOIN + IS NULL 找出右边缺失的记录。
-- 用 JOIN 是找不到这类用户的，这是最容易漏掉的一类人。
SELECT u.user_id, u.user_name, u.city, u.channel, u.register_date
FROM users u
LEFT JOIN orders o ON o.user_id = u.user_id
WHERE o.order_id IS NULL
ORDER BY u.register_date;

-- Q15　有退款中订单的用户
SELECT DISTINCT u.user_id, u.user_name, u.city
FROM orders o
JOIN users u ON u.user_id = o.user_id
WHERE o.status = '退款中'
ORDER BY u.user_id;

-- Q16　各城市的复购用户数（有效订单 ≥ 2 次）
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

-- ============================================================
-- D. 子查询与窗口函数
-- ============================================================

-- Q17　金额高于平均客单价的订单
-- 注意：子查询里也要带 status 过滤，否则平均值口径和主查询不一致。
SELECT order_id, user_id, product, amount
FROM orders
WHERE status = '已完成'
  AND amount > (SELECT AVG(amount) FROM orders WHERE status = '已完成')
ORDER BY amount DESC;

-- Q18　每个用户的首次下单日期
SELECT user_id,
       MIN(create_date) AS first_order_date,
       COUNT(*)         AS valid_orders
FROM orders
WHERE status = '已完成'
GROUP BY user_id
ORDER BY first_order_date;

-- Q19　每个用户的下单序号（组内排名）
-- 用途：算首单、复购间隔、第 N 单行为都基于这个序号。
SELECT user_id, order_id, create_date, amount,
       ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY create_date) AS rn
FROM orders
WHERE status = '已完成'
ORDER BY user_id, rn;

-- Q20　每个城市 GMV 排名前 2 的用户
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

-- Q21　按日累计 GMV
-- 窗口 SUM(...) OVER (ORDER BY ...) 做累计，不需要自连接。
SELECT create_date,
       ROUND(SUM(amount), 2)                    AS day_gmv,
       ROUND(SUM(SUM(amount)) OVER (ORDER BY create_date), 2) AS cum_gmv
FROM orders
WHERE status = '已完成'
GROUP BY create_date
ORDER BY create_date;

-- Q22　各商品 GMV 占总额的比例
SELECT product,
       ROUND(SUM(amount), 2) AS gmv,
       ROUND(SUM(amount) * 100 / SUM(SUM(amount)) OVER (), 2) AS pct_of_total
FROM orders
WHERE status = '已完成'
GROUP BY product
ORDER BY gmv DESC;

-- ============================================================
-- E. 留存与转化漏斗
-- ============================================================

-- Q23　次日留存
-- 口径：留存的分母是「全部注册用户」，分子是「注册后第 1 天有有效订单的用户」。
--       用 DATEDIFF(首单日, 注册日) = 1 判断，而不是看注册次日有没有任意订单。
WITH first_order AS (
  SELECT u.user_id,
         u.register_date,
         MIN(o.create_date) AS first_order_date
  FROM users u
  LEFT JOIN orders o
         ON o.user_id = u.user_id
        AND o.status = '已完成'
  GROUP BY u.user_id, u.register_date
)
SELECT COUNT(*)                                                        AS users,
       SUM(DATEDIFF(first_order_date, register_date) = 1)              AS d1_users,
       ROUND(SUM(DATEDIFF(first_order_date, register_date) = 1) * 100
             / COUNT(*), 2)                                            AS d1_retention_pct
FROM first_order;

-- Q24　7 日留存
WITH first_order AS (
  SELECT u.user_id,
         u.register_date,
         MIN(o.create_date) AS first_order_date
  FROM users u
  LEFT JOIN orders o
         ON o.user_id = u.user_id
        AND o.status = '已完成'
  GROUP BY u.user_id, u.register_date
)
SELECT COUNT(*)                                                        AS users,
       SUM(DATEDIFF(first_order_date, register_date) <= 7)             AS d7_users,
       ROUND(SUM(DATEDIFF(first_order_date, register_date) <= 7) * 100
             / COUNT(*), 2)                                            AS d7_retention_pct
FROM first_order;

-- Q25　注册 → 首单 转化率
-- 注意：分母是全部注册用户，不是下单用户；两个口径数字差很多。
SELECT (SELECT COUNT(*) FROM users)                          AS registered,
       COUNT(DISTINCT o.user_id)                            AS converted,
       ROUND(COUNT(DISTINCT o.user_id) * 100
             / (SELECT COUNT(*) FROM users), 2)              AS conversion_pct
FROM orders o
WHERE o.status = '已完成';

-- Q26　首单 → 复购 转化率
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

-- Q27　各渠道 7 日留存对比
-- 用途：判断哪个渠道带来的用户质量更高，而不是只看注册量。
WITH first_order AS (
  SELECT u.channel,
         u.user_id,
         u.register_date,
         MIN(o.create_date) AS first_order_date
  FROM users u
  LEFT JOIN orders o
         ON o.user_id = u.user_id
        AND o.status = '已完成'
  GROUP BY u.channel, u.user_id, u.register_date
)
SELECT channel,
       COUNT(*)                                                AS users,
       SUM(DATEDIFF(first_order_date, register_date) <= 7)      AS d7_users,
       ROUND(SUM(DATEDIFF(first_order_date, register_date) <= 7) * 100
             / COUNT(*), 2)                                    AS d7_pct
FROM first_order
GROUP BY channel
ORDER BY d7_pct DESC;
