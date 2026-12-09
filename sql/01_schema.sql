-- ============================================================
-- 01_schema.sql　建库建表
-- 数据库：practice（MySQL 8.0+ / 9.x，utf8mb4）
--
-- 用法：
--   mysql -u root -p < sql/01_schema.sql
--   mysql -u root -p < sql/02_seed.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS practice
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_0900_ai_ci;

USE practice;

-- 先建订单表，再建用户表（本文不设外键，靠索引与约定关联；
-- 若需要强约束可自行给 orders.user_id 加 FOREIGN KEY）

DROP TABLE IF EXISTS orders;
CREATE TABLE orders (
  order_id    INT            NOT NULL COMMENT '订单 ID',
  user_id     INT            NOT NULL COMMENT '下单用户 ID，关联 users.user_id',
  product     VARCHAR(20)    NOT NULL COMMENT '商品名称',
  amount      DECIMAL(10,2)  NOT NULL COMMENT '订单金额（元）',
  status      VARCHAR(10)    NOT NULL COMMENT '订单状态：已完成 / 已取消 / 退款中',
  create_date DATE           NOT NULL COMMENT '下单日期',
  PRIMARY KEY (order_id),
  KEY idx_user (user_id),
  KEY idx_date (create_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
  COMMENT='订单表（合成数据，用于 SQL 练习）';

DROP TABLE IF EXISTS users;
CREATE TABLE users (
  user_id       INT         NOT NULL COMMENT '用户 ID',
  user_name     VARCHAR(20) NOT NULL COMMENT '用户名',
  city          VARCHAR(10) NOT NULL COMMENT '所在城市',
  channel       VARCHAR(20) NOT NULL COMMENT '注册渠道：应用商店 / 朋友推荐 / 广告投放 / 搜索引擎',
  register_date DATE        NOT NULL COMMENT '注册日期',
  PRIMARY KEY (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
  COMMENT='用户表（合成数据，用于 SQL 练习）';
