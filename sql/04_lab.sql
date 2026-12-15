CREATE TABLE products (
 product VARCHAR(30) PRIMARY KEY, category VARCHAR(20) NOT NULL,
 price DECIMAL(10,2) NOT NULL, cost DECIMAL(10,2) NOT NULL
);
INSERT INTO products VALUES
('基础套餐','套餐',15,4),('高级套餐','套餐',498,150),('会员月卡','会员',30,8),
('会员季卡','会员',88,20),('会员年卡','会员',268,62),('会员周卡','会员',10,3);

CREATE TABLE staff (
 id INT PRIMARY KEY, name VARCHAR(20) NOT NULL, dept VARCHAR(20) NOT NULL,
 manager_id INT, salary INT NOT NULL, bonus INT
);
INSERT INTO staff VALUES
(1,'白杨','管理',NULL,32000,6000),(2,'乔木','研发',1,24000,3000),
(3,'李杉','运营',1,21000,NULL),(4,'陈溪','研发',2,16000,1200),
(5,'冯星','研发',2,16000,NULL),(6,'林凡','运营',3,14500,0),
(7,'易舟','运营',3,13500,900),(8,'韩月','研发',4,12000,500),
(9,'周源','运营',6,11000,NULL);

CREATE TABLE leads (
 id INT PRIMARY KEY, email VARCHAR(60), city VARCHAR(20), score INT, source_code VARCHAR(30)
);
INSERT INTO leads VALUES
(1,'  June@example.org ','杭州',88,'AD-2026-01'),(2,'kim@example.org','南京',67,'SEO-2026-01'),
(3,'june@example.org','杭州',94,'AD-2026-02'),(4,NULL,'苏州',NULL,'APP-2026-01'),
(5,'','  ',42,'REF-2026-05'),(6,'arya@example.org','武汉',90,'AD-2026-03'),
(7,'KIM@example.org','南京',77,'SEO-2026-08'),(8,'mira@example.org',NULL,0,'APP-2026-09'),
(9,'tian@example.org','武汉',78,'REF-2026-08'),(10,'neo@example.org',' 无锡 ',NULL,'AD-2026-11');

CREATE TABLE stock (
 sku INT PRIMARY KEY, item VARCHAR(30) NOT NULL UNIQUE, qty INT NOT NULL CHECK(qty>=0),
 price DECIMAL(10,2) NOT NULL CHECK(price>=0)
);
INSERT INTO stock VALUES (1,'笔记本',25,18),(2,'书签',0,5),(3,'钢笔',8,36),(4,'便签',2,6);

CREATE TABLE profiles (
 user_id INT PRIMARY KEY, info JSON NOT NULL
);
INSERT INTO profiles VALUES
(1,'{"plan":"pro","days":90,"tags":["SQL","BI"],"prefs":{"theme":"dark"}}'),
(2,'{"plan":"free","days":8,"tags":["Excel"],"prefs":{"theme":"light"}}'),
(3,'{"plan":"pro","days":30,"tags":["Python","SQL","BI"]}'),
(4,'{"plan":"free","days":2,"tags":[],"prefs":{"theme":"dark"}}'),
(5,'{"plan":"plus","days":60,"tags":["SQL","Excel"]}');
