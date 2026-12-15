"""课程清单。题号保持稳定，进度按题号保存。"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
LESSONS = []
TASKS = {}

def lesson(title, topic, guide, demo, page, rows=''):
    number = len(LESSONS)+1
    entry = dict(no=number, title=title, topic=topic, guide=guide, demo=demo,
                 link='https://dev.mysql.com/doc/refman/8.4/en/'+page+'.html', tasks=[])
    LESSONS.append(entry)
    for line in rows.strip().splitlines():
        name, prompt, hint, sql, *extra = line.split('|')
        add(name,prompt,hint,sql,extra[0] if extra else '')

def add(title, prompt, hint, sql, note='', *, key=None, check=''):
    l = LESSONS[-1]
    ident = key or '%d-%02d' % (l['no'],len(l['tasks'])+1)
    kind = 'query'
    if title.startswith('!'): kind='ordered'
    if title.startswith('+'): kind='change'
    if title.startswith('?'): kind='quiz'
    if kind=='change' and not check: check='SELECT * FROM stock ORDER BY sku'
    q=dict(id=ident, lesson=l['no'], title=title.lstrip('!+?'), text=prompt, hint=hint,
           sql=sql.strip().rstrip(';')+('' if kind=='quiz' else ';'), note=note, kind=kind, check=check)
    assert ident not in TASKS
    l['tasks'].append(q)
    TASKS[ident]=q

def original(names,hints,orders):
    n=len(LESSONS)
    ex=next((ROOT/'exercises').glob(f'第{n}课*')).read_text('utf8')
    ans=(ROOT/'answers'/f'答案_第{n}课.md').read_text('utf8')
    questions=re.findall(r'^\*\*(\d-\d\d)\*\*　([^\n]+(?:\n(?![>\n])[^\n]+)*)',ex,re.M)
    for (key,text),name,hint in zip(questions,names.split(),hints.split('|'),strict=True):
        part=ans.split('## '+key+'　')[1].split('\n## ')[0]
        sql=re.search(r'\x60{3}sql\n(.*?)\x60{3}',part,re.S)[1]
        notes=re.sub(r'\x60{3}sql\n.*?\x60{3}', '',part.split('\n',1)[1],flags=re.S)
        notes=notes.replace('**','').replace(chr(96),'').split('▸ **进阶')[0].strip(' \n-')
        if key=='1-20': notes='并列时按订单号升序再取一行。若要保留所有并列记录，可与 MAX(amount) 比较。'
        if key=='3-06': notes='所有用户都有订单。若改查从未成交的人，将状态条件放在 ON 里，可得到 3 位用户。'
        add(('!' if int(key[-2:]) in orders else '')+name,text.replace(chr(96),'').replace('\n',''),hint,sql,notes,key=key)

lesson('SQL 基础','入门','SELECT 决定返回哪些列，FROM 指定数据表。星号 * 代表这张表的全部列。先用 WHERE 筛行，再用 ORDER BY 排序，最后 LIMIT 限制行数。\nASC 从小到大，DESC 从大到小。并列时再加唯一键可稳定取出前 N 行。文本和日期用英文单引号包住。\n先运行右边的例子，观察列名和行数。再按题意修改并提交。可点「数据表」查看样本。',"""SELECT user_id, city
FROM users
WHERE city = '杭州'
ORDER BY user_id ASC
LIMIT 3;""",'select')
original('查看用户列表 精选用户字段 金额最高的五单 有多少座城市 统计注册渠道 筛选杭州用户 广告带来的用户 日期起点 大额订单 闭区间筛选 取消订单排序 年卡明细 姓名模糊查找 同时满足两个条件 多个候选城市 上半月注册用户 用户总数 订单总数 最早的三笔订单 最高金额的订单',
'用 * 选中全部字段。排序写在 LIMIT 之前。|将星号换成三个列名，用英文逗号分隔。|先按 amount DESC，再按 order_id ASC。|把 DISTINCT city 放在 COUNT 的括号里。|去重列换为 channel。|在 WHERE 后面比较 city 与字符串。|广告来源存储在 channel。|边界当天也算，用 >=。|只要严格大于 400 的记录。|BETWEEN 下限 AND 上限包含边界。|用 WHERE 选状态，ORDER BY 控制金额方向。|商品名存放在 product。|LIKE 中的 % 可以匹配零个或多个字符。|用 AND，同时检查 status 和 amount。|用 IN 列出两个字符串。|对 register_date 使用 BETWEEN。|COUNT(*) 统计所有行。|换成 orders 表，保留聚合函数。|日期从早到晚，同一天按订单号排序。|两列排序方向不同，最后 LIMIT 1。',{1,2,3,11,19,20})
lesson('聚合与分组','入门','分组前的一行是一笔明细，分组后的一行代表一组。COUNT(*) 数行，COUNT(列) 跳过 NULL，COUNT(DISTINCT 列) 先去重。\nWHERE 在聚合前筛原始行，HAVING 在聚合后筛组。SUM 是总额，AVG 是均值。先确定分母，再决定用哪个函数。\n本项目成交只看 status 为已完成的订单。GMV 是这些订单的金额之和，客单价按订单数计算。',"""SELECT city, COUNT(*) AS n
FROM users
GROUP BY city
HAVING COUNT(*) >= 10
ORDER BY n DESC;""",'aggregate-functions')
original('核对订单总量 成交总额 客单价 去重后的买家数 金额的两个极值 各状态订单数 城市分布 渠道分布 商品销量 全站商品收入 城市收入排行 热销门槛 高频买家 月度汇总 退款中的金额占比',
'每条订单计一次，不过滤状态。|先筛选已完成，再对 amount 求和。|对均值使用 ROUND 保留两位小数。|同一个 user_id 可以有多笔订单。|在同一行返回 MAX 和 MIN。|GROUP BY status 每个状态生成一行。|按 city 分组，按计数降序。|分组列选 channel。|不要提前排除未成交订单。|每个商品一行，先筛选已完成状态。|用 user_id 连接用户表，再按 city 分组。|用 HAVING COUNT(*) 检查分组大小。|先过滤已完成，再按 user_id 分组。|DATE_FORMAT 可以生成月份标签。|可以分别写三个标量子查询，也可以在聚合函数里用 CASE。',{7,11})
lesson('多表 JOIN','入门','先找两表共有的连接键。orders 的每一笔订单属于一位 users 用户，连接后仍是一笔订单一行。表别名能让同名字段来源更清楚。\nINNER JOIN 只保留匹配项。LEFT JOIN 保留左表全部记录，匹配不到的右侧字段为 NULL。要保留没成交的用户，把状态限制放在 ON 条件里。\n统计人数时防止一对多连接导致重复计数。用 COUNT(右表主键) 才能给未匹配者返回 0。',"""SELECT u.user_id, COUNT(o.order_id) AS n
FROM users u
LEFT JOIN orders o ON o.user_id = u.user_id
GROUP BY u.user_id;""",'join')
original('补齐订单明细 杭州用户下单记录 渠道收入 城市经营概览 高价订单与买家 没有订单的用户 退款用户去重 各城市复购人数 首次成交日期 收入最高的城市 杭州商品结构 高于客单价的订单',
'用 user_id 连接，按订单号升序取前 20 行。|通过用户表过滤城市，保留所有状态。|按 channel 分组计算订单数与收入。|买家要去重，订单按行计数。|先选已完成，再按金额降序和订单号升序。|保留全部用户，再查右表主键为空的行。|选 DISTINCT 及用户字段，避免同一人多行。|先按用户筛出复购者，再按城市计数。|对每位买家计算 MIN(create_date)。|分组汇总后降序只取第一组。|按城市和已完成状态筛选后分商品计数。|子查询和主查询都要筛选已完成。',{1,3,5,10,12})

lesson('空值与条件表达式','函数','NULL 表示未知。与它直接比较通常仍是未知，WHERE 只保留结果为真的行。用 IS NULL 检测缺失，用 COALESCE 选出第一个非空值。\nCASE 从上到下匹配，只返回第一个命中的分支。NULLIF(x,0) 可以将零分母转为 NULL。',"""SELECT id, COALESCE(bonus, 0) AS paid
FROM staff;""",'flow-control-functions',"""缺失的奖金|列出奖金未知的员工 id、name。奖金为 0 代表已知。|使用 IS NULL。|SELECT id,name FROM staff WHERE bonus IS NULL|第 6 号员工奖金为零，应排除。
到手收入|返回每位员工 id 和 salary 加 bonus 的总额，缺失的奖金按 0 计算。|先填补再相加。|SELECT id,salary+IFNULL(bonus,0) AS income FROM staff|NULL 加上任意数仍为 NULL。
评分分层|输出 leads 的 id 和等级。缺失为「待评」，90 及以上为 A，70 及以上为 B，其余为 C。|优先识别空值，然后从高分开始判断。|SELECT id,CASE WHEN score IS NULL THEN '待评' WHEN score>=90 THEN 'A' WHEN score>=70 THEN 'B' ELSE 'C' END AS grade FROM leads|若先判断 70 分，90 分也会被归入 B。
条件计数|每个部门输出 dept、总人数、已知奖金人数、奖金大于 0 的人数。|最后一列用 SUM(CASE WHEN ... THEN 1 ELSE 0 END)。|SELECT dept,COUNT(*),COUNT(bonus),SUM(CASE WHEN bonus>0 THEN 1 ELSE 0 END) FROM staff GROUP BY dept
零分母|返回每个 sku 及 price 除以 qty 的值，保留两位小数，零库存返回 NULL。|NULLIF 的两个参数相等时结果为 NULL。|SELECT sku,ROUND(price/NULLIF(qty,0),2) FROM stock
去掉空白|返回 leads 的 id 和清理后的 city。去除两端空格，空串和 NULL 都填「未知」。|从内到外组合 TRIM、NULLIF 与 COALESCE。|SELECT id,COALESCE(NULLIF(TRIM(city),''),'未知') FROM leads
状态透视|每种商品一行，输出 product、已完成金额、已取消金额、退款中金额。某状态无订单时填 0。|用三次条件求和，WHERE 不提前过滤。|SELECT product,SUM(CASE WHEN status='已完成' THEN amount ELSE 0 END),SUM(CASE WHEN status='已取消' THEN amount ELSE 0 END),SUM(CASE WHEN status='退款中' THEN amount ELSE 0 END) FROM orders GROUP BY product
补全上限|返回员工 id 和奖金封顶 1000 元后的金额。未知奖金按 0。|LEAST 取较小值，先处理空值。|SELECT id,LEAST(COALESCE(bonus,0),1000) FROM staff""")

lesson('文本清洗与查重','函数','原始表 leads 故意混有大小写差异、空白与重复邮箱。清洗顺序会影响结果，通常先 TRIM，再统一大小写，最后去重。\nMySQL 的 LENGTH 数字节，CHAR_LENGTH 数字符。SUBSTRING 从 1 开始。中文占用的字节数取决于编码，这里按 UTF-8 计算。',"""SELECT id, LOWER(TRIM(email)) AS norm
FROM leads
WHERE email IS NOT NULL;""",'string-functions',"""统一邮箱|输出线索 id 和清洗后的邮箱，去掉首尾空格并转小写，排除空串和缺失。|用 TRIM(email) <> '' 同时排除两类无效值。|SELECT id, LOWER(TRIM(email)) FROM leads WHERE TRIM(email)<>''
重复邮箱|列出清洗后出现两次及以上的有效邮箱及出现次数。|分组表达式也需要统一格式。|SELECT LOWER(TRIM(email)) AS mail,COUNT(*) FROM leads WHERE TRIM(email)<>'' GROUP BY LOWER(TRIM(email)) HAVING COUNT(*)>=2
渠道前缀|返回每条线索 id 和 source_code 第一个短横线之前的渠道代码。|SUBSTRING_INDEX 的第三个参数传 1。|SELECT id,SUBSTRING_INDEX(source_code,'-',1) FROM leads
批次尾号|输出 id 和 source_code 的最后一段，保留前导零。|负数从右边起算。|SELECT id,SUBSTRING_INDEX(source_code,'-',-1) FROM leads
取姓氏|统计每个姓氏的人数。假设均为单字姓，返回姓氏、人数。|SUBSTRING 从第 1 位取 1 个字符。|SELECT SUBSTRING(user_name,1,1),COUNT(*) FROM users GROUP BY SUBSTRING(user_name,1,1)
姓名标签|每位用户输出 user_id 和「城市 · 姓名」格式的标签，中点两边各一个空格。|CONCAT 可接受多个参数。|SELECT user_id,CONCAT(city,' · ',user_name) FROM users
中文长度|每件商品输出 product、字符数、UTF-8 字节数。|比较 CHAR_LENGTH 和 LENGTH。|SELECT product,CHAR_LENGTH(product),LENGTH(product) FROM products
批量替换|只查询，不改表。展示线索 id 和将 source_code 中短横线全换成斜杠后的文本。|REPLACE 接收原文、旧文本、新文本。|SELECT id,REPLACE(source_code,'-','/') FROM leads
匿名昵称|返回用户 id 和昵称，将每个用户名保留首字，之后统一接两个星号。|组合 SUBSTRING 和 CONCAT。|SELECT user_id,CONCAT(SUBSTRING(user_name,1,1),'**') FROM users""")

lesson('日期与时间窗口','函数','日期区间推荐左闭右开，例如 10 月从 10 月 1 日开始，到 11 月 1 日之前结束。这样即使字段以后增加时分秒也不会漏掉月底记录。\nDATEDIFF(结束日,开始日) 按天相减。统计第 N 天要判断差值等于 N，前 N 天要明确是否包含当天。数据截止 2026-11-17。',"""SELECT order_id, DATE_FORMAT(create_date, '%Y-%m') AS ym
FROM orders
LIMIT 5;""",'date-and-time-functions',"""一个自然月|统计 2026 年 10 月所有订单数和金额，包含全部状态。使用日期范围。|从十月一日起，到十一月一日之前。|SELECT COUNT(*),SUM(amount) FROM orders WHERE create_date>='2026-10-01' AND create_date<'2026-11-01'
!逐日成交|输出每天的成交日期、已完成单数、成交额，按日期升序。无成交日不用展示。|按 create_date 分组。|SELECT create_date,COUNT(*),SUM(amount) FROM orders WHERE status='已完成' GROUP BY create_date ORDER BY create_date
注册到首单|每位买家输出 user_id 与注册到首次完成订单间隔的天数。|先按用户取最小成交日期再相减。|SELECT u.user_id,DATEDIFF(MIN(o.create_date),u.register_date) FROM users u JOIN orders o ON u.user_id=o.user_id WHERE o.status='已完成' GROUP BY u.user_id,u.register_date
注册当日|输出注册当天有成交的去重用户编号。|两个日期相等，记得排除取消及退款。|SELECT DISTINCT u.user_id FROM users u JOIN orders o ON o.user_id=u.user_id WHERE o.status='已完成' AND o.create_date=u.register_date
!每月新客|按注册月份升序，输出 YYYY-MM 和新注册人数。|用 DATE_FORMAT 提取年和月。|SELECT DATE_FORMAT(register_date,'%Y-%m') AS ym,COUNT(*) FROM users GROUP BY ym ORDER BY ym
周末订单|统计所有周六、周日的已完成订单总数。|WEEKDAY 从周一的 0 到周日的 6。|SELECT COUNT(*) FROM orders WHERE WEEKDAY(create_date)>=5 AND status='已完成'
月底注册|输出注册日为该月最后一天的 user_id 和 register_date。|用 LAST_DAY 求月末，空集也是合法结果。|SELECT user_id,register_date FROM users WHERE register_date=LAST_DAY(register_date)
近七天成交|以 2026-11-17 为最后一天，统计含当天最近 7 个自然日的已完成单数和总额。|差值从 0 到 6。|SELECT COUNT(*),SUM(amount) FROM orders WHERE status='已完成' AND DATEDIFF('2026-11-17',create_date) BETWEEN 0 AND 6""")
lesson('多表关系与集合','进阶','连接会横向增加列，UNION 会纵向叠加结果，列数和含义必须对齐。UNION 去重，UNION ALL 保留重复项。\n自连接让同一张表扮演两个角色。若一张订单同时连接多条重复维度记录，金额也会被放大。可先按键汇总再连接。',"""SELECT s.name, m.name AS manager
FROM staff s LEFT JOIN staff m
  ON s.manager_id = m.id;""",'union',"""上下级名单|返回员工 id、员工姓名、直属主管姓名，没有上级的员工也保留。|把 staff 分别当员工和主管使用。|SELECT s.id,s.name,m.name FROM staff s LEFT JOIN staff m ON s.manager_id=m.id
有多少下属|每位员工输出 id、直属下属人数，包括零人。|将主管放在左侧，计数右侧员工 id。|SELECT m.id,COUNT(s.id) FROM staff m LEFT JOIN staff s ON s.manager_id=m.id GROUP BY m.id
从未售出的商品|列出没有任何已完成订单的商品名称。|以 products 为左表，把状态条件写进 ON。|SELECT p.product FROM products p LEFT JOIN orders o ON p.product=o.product AND o.status='已完成' WHERE o.order_id IS NULL
全量目录|返回目录中所有 product 和已完成销量，包括 0。|保留左侧，COUNT 右侧非空键。|SELECT p.product,COUNT(o.order_id) FROM products p LEFT JOIN orders o ON o.product=p.product AND o.status='已完成' GROUP BY p.product
品类毛利|返回 category、已完成销售额、毛利。每笔商品数量按 1 算，毛利为实付减成本。|按 product 连接目录，求差值之和。|SELECT p.category,SUM(o.amount),SUM(o.amount-p.cost) FROM orders o JOIN products p ON p.product=o.product WHERE o.status='已完成' GROUP BY p.category
生成城市矩阵|生成所有用户城市与商品品类的不同组合，返回 city、category。|两个去重子查询做 CROSS JOIN。|SELECT c.city,p.category FROM (SELECT DISTINCT city FROM users) c CROSS JOIN (SELECT DISTINCT category FROM products) p
合并城市|合并 users 和 leads 的所有不同城市。清理首尾空格，去掉 NULL 和空串。|用 UNION 合并单列结果。|SELECT city FROM users UNION SELECT TRIM(city) FROM leads WHERE TRIM(city)<>''
两套名单|分两列返回 users 的 user_name 与标签「用户」、staff 的 name 与标签「员工」。保留所有重名。|重复行也要保留，用 UNION ALL。|SELECT user_name,'用户' AS role_name FROM users UNION ALL SELECT name,'员工' FROM staff""")

lesson('子查询与 EXISTS','进阶','标量子查询应返回至多一行一列，适合均值或极值比较。相关子查询会引用外层的字段，读题时先分清内层算的是全站还是当前组。\nEXISTS 只关心是否存在匹配行。NOT IN 的候选集合含 NULL 时可能得到未知值，查缺失通常用 NOT EXISTS 更直观。',"""SELECT p.product FROM products p
WHERE EXISTS (
  SELECT 1 FROM orders o WHERE o.product=p.product
);""",'subqueries',"""高于部门均薪|输出工资严格高于本部门平均工资的员工 id、name、salary。|内层按外层员工的 dept 限定范围。|SELECT s.id,s.name,s.salary FROM staff s WHERE s.salary>(SELECT AVG(t.salary) FROM staff t WHERE t.dept=s.dept)
并列最高薪|输出每个部门所有最高薪员工的 dept、id、salary。|对比同部门最大工资，保留并列。|SELECT dept,id,salary FROM staff s WHERE salary=(SELECT MAX(salary) FROM staff x WHERE x.dept=s.dept)
从未成交|列出从没有已完成订单的用户编号和姓名。|NOT EXISTS 内只寻找已完成订单。|SELECT u.user_id,u.user_name FROM users u WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.user_id=u.user_id AND o.status='已完成')
买过两个品类|找出已完成订单同时包含会员和套餐的用户 id，每位一行。|连接商品目录，去重品类后计数。|SELECT o.user_id FROM orders o JOIN products p ON p.product=o.product WHERE o.status='已完成' GROUP BY o.user_id HAVING COUNT(DISTINCT p.category)=2
只退款未成交|返回有退款中订单且没有已完成订单的用户 id。|用 EXISTS 和 NOT EXISTS 验证两个独立条件。|SELECT user_id FROM users u WHERE EXISTS(SELECT 1 FROM orders o WHERE o.user_id=u.user_id AND status='退款中') AND NOT EXISTS(SELECT 1 FROM orders o WHERE o.user_id=u.user_id AND status='已完成')
超过买家均值|输出累计成交额高于所有买家平均累计成交额的 user_id 和成交额。|先每位买家一行，然后再求平均。|SELECT user_id,SUM(amount) AS gmv FROM orders WHERE status='已完成' GROUP BY user_id HAVING SUM(amount)>(SELECT AVG(g) FROM (SELECT SUM(amount) AS g FROM orders WHERE status='已完成' GROUP BY user_id) t)
不带团队的人|找出不是任何人直属主管的员工 id、name。|manager_id 中有 NULL，适合用 NOT EXISTS。|SELECT id,name FROM staff s WHERE NOT EXISTS (SELECT 1 FROM staff t WHERE t.manager_id=s.id)
每人最近一次订单|每个下过单的用户输出 user_id、order_id、create_date，含所有状态。同日选订单号最大的一笔。|子查询排序后只返回最靠前的订单号。|SELECT user_id,order_id,create_date FROM orders o WHERE order_id=(SELECT order_id FROM orders k WHERE k.user_id=o.user_id ORDER BY create_date DESC,order_id DESC LIMIT 1)""")

lesson('CTE 与递归查询','进阶','用 WITH 给中间结果命名，后面的查询可以继续引用。先单独检验每一层的行数、唯一键，再拼接下一层。\n递归 CTE 由起点和递归成员组成，常用 UNION ALL 连接。要写终止条件。MySQL 会按起点推断列类型，构造长路径时要为起点预留长度。',"""WITH RECURSIVE seq(n) AS (
  SELECT 1 UNION ALL
  SELECT n+1 FROM seq WHERE n<5
)
SELECT n FROM seq;""",'with',"""!买家分层|输出已完成订单数以及对应买家人数，按单数升序，排除零单。|先一人一行，外层按计数再次分组。|WITH b AS (SELECT user_id,COUNT(*) AS n FROM orders WHERE status='已完成' GROUP BY user_id) SELECT n,COUNT(*) FROM b GROUP BY n ORDER BY n
复用成交明细|输出累计成交额最高的全部用户 id、累计成交额。保留并列。|将每个用户的成交总额命名为 g，再与 MAX(g) 比较。|WITH b AS (SELECT user_id,SUM(amount) AS g FROM orders WHERE status='已完成' GROUP BY user_id) SELECT user_id,g FROM b WHERE g=(SELECT MAX(g) FROM b)
两个指标对账|返回全部已完成订单总额、按城市汇总后再相加的总额。|用两个 CTE 拆开明细和城市汇总。|WITH paid AS (SELECT * FROM orders WHERE status='已完成'), c AS (SELECT u.city,SUM(p.amount) AS g FROM paid p JOIN users u ON p.user_id=u.user_id GROUP BY u.city) SELECT (SELECT SUM(amount) FROM paid),SUM(g) FROM c
!生成序列|从 1 递增到 12，输出一列整数，升序。|递归条件写在产生下一行的 SELECT 内。|WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM seq WHERE n<12) SELECT n FROM seq ORDER BY n
!填补空档|按 1 到 7 升序输出 2026 年 10 月前七天的日号与当日成交单数，零单也展示。|用序列作为左表，DAY 和 MONTH 连接订单。|WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM seq WHERE n<7) SELECT n,COUNT(o.order_id) FROM seq LEFT JOIN orders o ON DAY(o.create_date)=n AND MONTH(o.create_date)=10 AND o.status='已完成' GROUP BY n ORDER BY n
组织层级|输出所有员工 id、所在层级，最高主管的层级为 0。|从 manager_id 为空的根节点开始，递归查下属。|WITH RECURSIVE org(id,lvl) AS (SELECT id,0 FROM staff WHERE manager_id IS NULL UNION ALL SELECT s.id,t.lvl+1 FROM staff s JOIN org t ON s.manager_id=t.id) SELECT id,lvl FROM org
间接下属|列出 2 号主管的所有直接和间接下属 id，排除本人。|起点选择 manager_id=2 的员工。|WITH RECURSIVE team(id) AS (SELECT id FROM staff WHERE manager_id=2 UNION ALL SELECT s.id FROM staff s JOIN team t ON s.manager_id=t.id) SELECT id FROM team""")

lesson('排名与窗口函数','进阶','GROUP BY 压缩行数，窗口函数保留每一行。PARTITION BY 决定在哪一组内计算，窗口内 ORDER BY 决定排序，最外层 ORDER BY 决定展示顺序。\nROW_NUMBER 逐行编号，RANK 并列后跳号，DENSE_RANK 并列不跳号。排名若需保留同薪并列，别在窗口排序键中添加员工编号。',"""SELECT id, dept, salary,
  RANK() OVER (PARTITION BY dept ORDER BY salary DESC) AS rk
FROM staff;""",'window-functions-usage',"""工资连续排名|返回 id、dept、salary 及部门内工资降序的连续排名，同薪同名次。|用 DENSE_RANK 保留并列，不跳名次。|SELECT id,dept,salary,DENSE_RANK() OVER(PARTITION BY dept ORDER BY salary DESC) AS rk FROM staff
第二档工资|返回每个部门第二高工资档的所有员工 dept、id、salary。|先计算 DENSE_RANK，再在外层过滤。|WITH r AS (SELECT *,DENSE_RANK() OVER(PARTITION BY dept ORDER BY salary DESC) AS rk FROM staff) SELECT dept,id,salary FROM r WHERE rk=2
各部门前两人|每个部门最多两人，返回 dept、id、salary，工资越高越优先，同薪取 id 小者。|ROW_NUMBER 每人一个序号。|WITH r AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY dept ORDER BY salary DESC,id) AS rn FROM staff) SELECT dept,id,salary FROM r WHERE rn<=2
薪资偏差|输出 id、salary、工资减本部门平均工资的差，差值保留两位小数。|AVG 也可配合 OVER。|SELECT id,salary,ROUND(salary-AVG(salary) OVER(PARTITION BY dept),2) FROM staff
!累计成交额|按成交日升序展示日期、当天成交额、截至当天的累计成交额。|先按日聚合，再以日期作为窗口顺序。|WITH d AS (SELECT create_date AS dt,SUM(amount) AS g FROM orders WHERE status='已完成' GROUP BY create_date) SELECT dt,g,SUM(g) OVER(ORDER BY dt ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) FROM d ORDER BY dt
相邻订单间隔|每笔已完成订单输出 order_id、user_id、与该用户上笔成交的间隔天数，首笔为 NULL。同日按订单号升序。|LAG 取前一行的日期，再做 DATEDIFF。|SELECT order_id,user_id,DATEDIFF(create_date,LAG(create_date) OVER(PARTITION BY user_id ORDER BY create_date,order_id)) FROM orders WHERE status='已完成'
下一次购买|每笔已完成订单输出 order_id 和同一买家下一笔成交日期，最后一次返回 NULL。同日按订单号升序。|LEAD 取下一行。|SELECT order_id,LEAD(create_date) OVER(PARTITION BY user_id ORDER BY create_date,order_id) FROM orders WHERE status='已完成'
!三期移动均值|按日期升序输出成交日和最近三个有成交日的日成交额均值，含当天，不足三天取已有天数，保留两位。|明确写 ROWS BETWEEN 2 PRECEDING AND CURRENT ROW。|WITH d AS (SELECT create_date AS dt,SUM(amount) AS g FROM orders WHERE status='已完成' GROUP BY create_date) SELECT dt,ROUND(AVG(g) OVER(ORDER BY dt ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),2) FROM d ORDER BY dt
品类内贡献|输出 category、product 和其成交额占本品类成交总额的百分数，保留两位，仅列成交商品。|品类分区汇总作分母。|SELECT p.category,p.product,ROUND(SUM(o.amount)*100.0/SUM(SUM(o.amount)) OVER(PARTITION BY p.category),2) FROM products p JOIN orders o ON o.product=p.product WHERE o.status='已完成' GROUP BY p.category,p.product""")

lesson('JSON 半结构化数据','进阶','profiles.info 保存对象。路径 $ 指根节点，点号进入属性，数组下标从 0 开始。先用 JSON_EXTRACT 取值，再用 JSON_UNQUOTE 拿到普通文本。\nMySQL 原生 JSON 类型会校验写入值。离线练习仅覆盖本课用到的 JSON 路径、标量和数组长度，完整 JSON_TABLE 等功能请在 MySQL 中实验。',"""SELECT user_id,
  JSON_UNQUOTE(JSON_EXTRACT(info,'$.plan')) AS plan
FROM profiles;""",'json-search-functions',"""读取套餐|输出 user_id 和不带引号的 plan 字符串。|根节点后加 .plan。|SELECT user_id,JSON_UNQUOTE(JSON_EXTRACT(info,'$.plan')) FROM profiles
读取嵌套设置|返回 user_id 和 prefs 下的 theme，缺失时填 default。|路径可以包含两个点号。|SELECT user_id,COALESCE(JSON_UNQUOTE(JSON_EXTRACT(info,'$.prefs.theme')),'default') FROM profiles
取第一个标签|列出 user_id 和第一个标签文本，没有标签时为 NULL。|数组起点为 [0]。|SELECT user_id,JSON_UNQUOTE(JSON_EXTRACT(info,'$.tags[0]')) FROM profiles
多标签用户|返回有至少两个标签的 user_id 及标签个数。|用 JSON_LENGTH(info,'$.tags')。|SELECT user_id,JSON_LENGTH(info,'$.tags') FROM profiles WHERE JSON_LENGTH(info,'$.tags')>=2
活跃会员|返回 days 数值至少为 30 的 user_id。|数值可以直接与整数比较。|SELECT user_id FROM profiles WHERE JSON_EXTRACT(info,'$.days')>=30
关联档案|输出 plan 为 pro 的用户编号、姓名、城市。|先连接用户表，再比较解出的文本。|SELECT u.user_id,u.user_name,u.city FROM users u JOIN profiles p ON u.user_id=p.user_id WHERE JSON_UNQUOTE(JSON_EXTRACT(p.info,'$.plan'))='pro'""")
lesson('增删改与事务','实操','这些题会比较执行后的完整库存表。每次运行都从同一份初始数据开始，可一次提交多条语句。现实中请先用 SELECT 检查影响范围，并在测试库验证。\n事务将一组修改作为整体处理。START TRANSACTION 开启，COMMIT 提交，ROLLBACK 撤销。保存点允许仅撤销后一部分。练习台模拟单连接的 DML，无法模拟 InnoDB 并发锁或 DDL 隐式提交。',"""START TRANSACTION;
UPDATE stock SET qty=qty+3 WHERE sku=2;
ROLLBACK;
SELECT * FROM stock;""",'commit',"""+新增库存|新增商品，sku 为 5，品名「墨水」，库存 12，单价 9.50。保留原有数据。|INSERT 指定列名，VALUES 的顺序与之一致。|INSERT INTO stock(sku,item,qty,price) VALUES (5,'墨水',12,9.5)
+多行插入|一次新增两种商品。5 号「信封」库存 20 单价 2，6 号「尺子」库存 15 单价 4。|VALUES 后使用两组括号。|INSERT INTO stock VALUES (5,'信封',20,2),(6,'尺子',15,4)
+入库登记|给 3 号商品补货 7 件，保留原来的价格。|SET qty=qty+增量，只改目标 sku。|UPDATE stock SET qty=qty+7 WHERE sku=3
+折扣与精度|给单价至少 10 元的商品打九折，保留两位小数。|先用原价筛选，再乘 0.9。|UPDATE stock SET price=ROUND(price*0.9,2) WHERE price>=10
+清理零库存|只删除库存为 0 的商品。|先确认 WHERE 条件，DELETE 不写星号。|DELETE FROM stock WHERE qty=0
+库存兜底|把库存不足 5 的商品补到 5 ，其他商品数量不变。|可用条件更新或 GREATEST。|UPDATE stock SET qty=5 WHERE qty<5
+两步调拨|在同一事务中把 1 号库存减 3，2 号库存加 3，然后提交。|写出开始事务、两条更新与提交。|START TRANSACTION; UPDATE stock SET qty=qty-3 WHERE sku=1; UPDATE stock SET qty=qty+3 WHERE sku=2; COMMIT|判题还会检查事务边界是否存在。
+撤销误删|先把 3 号库存加 2，设置保存点 p，删除所有库存，再回滚到 p 并提交。|使用 SAVEPOINT p 与 ROLLBACK TO p。|START TRANSACTION; UPDATE stock SET qty=qty+2 WHERE sku=3; SAVEPOINT p; DELETE FROM stock; ROLLBACK TO p; COMMIT""")

lesson('建表、索引与视图','实操','结构练习在独立内存库进行，可以直接创建新表和视图。每次从原始七张表重新开始，题与题之间没有依赖关系。\n主键唯一标识一行，UNIQUE 保护业务唯一性，NOT NULL 与 CHECK 约束取值。视图保存查询定义。索引会增加写入和存储成本，是否使用取决于执行计划。\n实际 MySQL 中用 SHOW CREATE TABLE、SHOW INDEX、EXPLAIN 检查。离线判题使用内置元数据检查，侧重字段、索引键与结果。',"""CREATE TABLE demo (
  id INT PRIMARY KEY,
  name VARCHAR(30) NOT NULL
);
INSERT INTO demo VALUES (1,'雨');
SELECT * FROM demo;""",'create-table')
for title,task,hint,answer,check in [
('第一张表','创建 books，依次包含 id INT 主键、title VARCHAR(60) 非空、price DECIMAL(10,2) 非空。','类型的长度和小数位也是表定义的一部分。','CREATE TABLE books(id INT PRIMARY KEY,title VARCHAR(60) NOT NULL,price DECIMAL(10,2) NOT NULL)','@table books'),
('复合主键','创建 enroll，student_id INT 和 course_id INT 均非空，按此顺序组成联合主键。','把两列写进同一个 PRIMARY KEY。','CREATE TABLE enroll(student_id INT NOT NULL,course_id INT NOT NULL,PRIMARY KEY(student_id,course_id))','@table enroll'),
('新增字段','给 stock 末尾添加非空列 reserved INT，默认值 0。','用 ALTER TABLE 和 ADD COLUMN。','ALTER TABLE stock ADD COLUMN reserved INT NOT NULL DEFAULT 0','@table stock'),
('组合索引','在 orders 上建立名为 idx_buyer_date 的普通索引，依次覆盖 user_id、create_date。','列的先后顺序需要匹配。','CREATE INDEX idx_buyer_date ON orders(user_id,create_date)','@index idx_buyer_date'),
('创建视图','建立 paid_orders 视图，只保留已完成订单的 order_id、user_id、amount 三列。','CREATE VIEW 后接 AS SELECT。','CREATE VIEW paid_orders AS SELECT order_id,user_id,amount FROM orders WHERE status=\'已完成\'','@view paid_orders'),
('汇总视图','建立 city_sales 视图，包含 city 和 gmv 两列，仅统计已完成订单。','连接 users，按城市汇总，为金额起别名 gmv。',"CREATE VIEW city_sales AS SELECT u.city,SUM(o.amount) AS gmv FROM users u JOIN orders o ON u.user_id=o.user_id WHERE o.status='已完成' GROUP BY u.city",'@view city_sales'),
('表间复制','建表 low_stock，从 stock 复制库存不足 10 的 sku、item、qty 及数据。','CREATE TABLE ... AS SELECT 可以复制查询结果，索引和约束需要另建。','CREATE TABLE low_stock AS SELECT sku,item,qty FROM stock WHERE qty<10','@copy low_stock')]:
    add('+'+title,task,hint,answer,check=check)

lesson('经营分析实战','实操','先确定统计对象与时间，再写 SQL。成交仅看已完成。对转化率要明确分子是用户还是订单，分母是所有注册用户还是已成交买家。\n下单留存按注册后第 N 天当天有成交的用户计算。观察截止日为 2026-11-17，剔除尚未观察满 N 天的注册用户。金额和百分数统一保留两位小数。',"""SELECT status, COUNT(*) AS orders, SUM(amount) AS total
FROM orders GROUP BY status;""",'group-by-handling')
cases=[
('最近注册的 20 位用户，返回用户表五列。日期降序，同日按编号升序。','两列排序后使用 LIMIT。'),
('杭州用户的编号、姓名、渠道、注册日期，按注册日期升序。','只需要 users 表。'),
('2026 年 11 月广告投放注册的用户编号、姓名、城市、日期，按注册日期升序。','日期范围要限定上下界。'),
('金额在 300 到 800 之间的订单号、用户编号、商品、金额、日期。','BETWEEN 包含两端。'),
('所有状态中金额最高的 10 笔订单，输出 orders 全部字段，金额降序，同额按订单号升序。','并列时按唯一键排序。'),
('一行输出已完成订单数、GMV、客单价和去重买家数。','先过滤状态，再使用四个聚合表达式。'),
('返回各状态、订单数、总金额，按数量降序。','按 status 分组。'),
('城市、成交买家数、已完成单数、GMV，按 GMV 降序。','买家用 DISTINCT。'),
('对已完成订单至少 5 笔的渠道，返回渠道、成交单数、GMV、客单价，按 GMV 降序。','聚合以后用 HAVING。'),
('各成交商品、成交单数、买家数、GMV，按 GMV 降序。','一位买家可能重复购买。'),
('按月升序输出 YYYY-MM、成交单数和 GMV。','DATE_FORMAT 产生月份。'),
('按订单日期、订单号均升序展示前 30 笔订单号、姓名、城市、商品、金额、状态和日期。','先补全用户信息。'),
('列出有成交的城市与商品组合、成交单数和 GMV。','分组使用两列。'),
('返回没有任何订单的用户全部字段。','观察空结果和列结构。'),
('返回有退款中订单的用户编号、姓名和城市，每人只出现一次。','只选择用户维度并去重。'),
('返回每个有复购买家的城市与复购买家人数，成交至少两次视为复购。','用户粒度的聚合放在内层。'),
('金额高于已完成订单均值的成交订单号、用户编号、商品、金额。','统一内外层筛选范围。'),
('有成交用户的编号、首次成交日期与成交单数。','用 MIN 求日期最小值。'),
('成交明细输出用户编号、订单号、日期、金额和用户内购买序号，按日期与订单号升序编号。','窗口内先分用户，再排序。'),
('各城市买家 GMV 排名不大于 2 的城市、姓名、GMV、名次，并列跳号。','先聚合，再按城市做 RANK。'),
('按日升序列出成交日期、日 GMV 和累计 GMV。','窗口内再累加聚合结果。'),
('成交商品、GMV、占全站 GMV 的百分数，按 GMV 降序。','窗口 OVER() 表示全部行。'),
('输出已满 1 天的用户数、次日成交人数、次日下单留存百分数。','注册截至 11 月 16 日，天数差等于 1。'),
('输出已满 7 天的用户数、第 7 天成交人数、第 7 天下单留存百分数。','注册截至 11 月 10 日，天数差等于 7。'),
('输出注册人数、成交人数、注册到成交的转化百分数。','成交用户去重，注册数用独立子查询。'),
('输出成交买家数、复购买家数、复购买家占比百分数。','先按买家计数，复购至少 2 笔。'),
('按渠道输出渠道、已满 7 天的注册人数、第 7 天成交人数、下单留存百分数。','左连接保留零成交的渠道，按用户去重。')]
parts=re.split(r'^-- Q\d+　', (ROOT/'sql/03_queries.sql').read_text('utf8'),flags=re.M)[1:]
for i,(part,(task,hint)) in enumerate(zip(parts,cases,strict=True),1):
    name,sql=part.split('\n',1)
    add(('!' if i in {1,2,3,5,7,8,9,10,11,12,21,22} else '')+name, task,hint,re.sub(r'^--.*','',sql,flags=re.M).strip())
def quiz(name,guide,demo,link,rows):
    lesson(name,'MySQL 专项',guide,demo,link)
    for line in rows.strip().splitlines():
        title,question,choices,correct,reason=line.split('|')
        add('?'+title,question,'回顾本课讲解，注意题干中的限定条件。',correct,reason)
        LESSONS[-1]['tasks'][-1]['options']=choices.split('/')

quiz('类型、键与范式','落表前先定义一行表示什么，再选主键与约束。DECIMAL 用定点精度表示金额，VARCHAR 容纳变长字符。字符集规定编码，排序规则影响比较与排序。\n一范式关注属性是否原子，二范式排除非主属性对候选键一部分的依赖，三范式还需考虑传递依赖。订单可能有多件商品时，把商品和数量放到订单行表。',"""CREATE TABLE order_items (
  order_id INT NOT NULL,
  line_no INT NOT NULL,
  qty INT NOT NULL CHECK(qty>0),
  unit_price DECIMAL(10,2) NOT NULL,
  PRIMARY KEY(order_id,line_no),
  FOREIGN KEY(order_id) REFERENCES orders(order_id)
) ENGINE=InnoDB;""",'data-types',"""金额类型|需要精确保存带两位小数的金额，选哪个类型更合适？|FLOAT/DECIMAL(10,2)/VARCHAR(10)|B|DECIMAL 使用定点精度。10 是总位数，2 是小数位数。
选择主键|同一订单内行号唯一，单独行号可重复。怎样表达这条规则？|只用行号作主键/只用订单号作主键/用订单号和行号作联合主键|C|联合键要求整组唯一，各组成列可以分别重复。
关系拆分|同一位用户有多个地址，要按城市检索与更新。如何建模？|独立地址表，用 user_id 关联/用逗号拼成字符串/固定设置 20 个地址列|A|一行一个地址，便于筛选、约束和扩展。
历史价格|商品下月将调价。为重现当时成交额，订单明细应保存什么？|当前目录价格/交易当时的实际单价和数量/仅商品名称|B|历史事实需要快照，直接套用新目录价格会改写历史。
外键方向|要防止无对应用户的订单，外键写在哪里？|让订单的 user_id 引用用户主键/让用户主键引用订单金额/只给订单建普通索引|A|外键检查引用关系。若必须有用户，还需将该列设为 NOT NULL。
字符编码|要可靠保存含四字节 Unicode 字符的文本，应使用什么字符集？|ascii/latin1/utf8mb4|C|表、列与连接的字符集需要协调一致。
排序规则|想判断不同大小写的两个邮箱比较时是否相等，优先看哪里？|表的行数/比较表达式采用的 collation/缓冲池大小|B|字符集与比较规则是两个概念。大小写敏感性会影响去重和唯一索引。
时间类型|需要按会话时区转换展示同一个时间点，优先考虑什么？|TIMESTAMP/DATE/TIME|A|TIMESTAMP 在会话时区与 UTC 之间转换，DATETIME 适合直接保存日历时间。""")

quiz('索引与执行计划','联合索引 (user_id, create_date) 适合按用户筛选后再按日期查范围。过滤、排序、回表成本都影响优化器选择。覆盖索引能从索引本身提供所需列。\nEXPLAIN 先看 type、key、rows、filtered 和 Extra。rows 是估算值，EXPLAIN ANALYZE 会实际执行受支持的语句，应选可控的小型查询。',"""EXPLAIN
SELECT order_id, create_date
FROM orders
WHERE user_id=7 AND create_date>='2026-11-01'
ORDER BY create_date;""",'multiple-column-indexes',"""最左前缀|有索引 (a,b,c)，哪个等值条件直接覆盖前两个连续键？|b 和 c/a 和 b/仅 c|B|连续前缀从 a 开始。其他条件仍可能得到其他访问路径。
日期范围|created_at 上有普通索引，查 2026 年 11 月更适合哪个写法？|只写 MONTH(created_at)=11/将日期转成字符再截取/用月初到下月初的左闭右开区间|C|范围直接约束原列，还避免把不同年份混在一起。
覆盖索引|怎样理解一次查询被索引覆盖？|所需字段都能从索引取得/索引一定包含表的每一列/索引必然比全表扫描快|A|覆盖是相对于具体查询而言，减少 SELECT 列有机会避免回表。
计划中的 key|传统 EXPLAIN 的 key 列表示什么？|表的主键定义/实际选用的索引/全部候选索引|B|possible_keys 给候选，key 展示选用项，也可能为空。
估计行数|EXPLAIN 中 rows 等于 1000，意味着什么？|结果恰好 1000 行/耗时 1000 毫秒/优化器估计需要检查的行数|C|估计依赖统计信息，实际行数可能不同。
验证计划|哪条命令会实际运行被分析的 SELECT 并报告执行信息？|EXPLAIN ANALYZE/SHOW TABLES/DESCRIBE 表名|A|实际执行有成本，需要控制范围。
分页|按唯一 id 升序浏览下一页且已知上一页末尾 id，哪种更适合深分页？|随机排序/从大偏移量丢弃记录/WHERE id > 上一页末尾值再 ORDER BY id LIMIT 20|C|基于游标值的分页可利用范围定位，适合连续翻页。
索引成本|为何不把所有列都单独建索引？|MySQL 只允许一个索引/占用空间且增加写入维护成本/索引会令 JOIN 无效|B|围绕高频查询建索引，结合计划与实际数据验证。""")

quiz('InnoDB 事务与锁','事务的原子性、一致性、隔离性、持久性合称 ACID。InnoDB 默认隔离级别是可重复读，真实实例可重新配置。普通一致性读与加锁读的可见性不同。\n双会话实验只在独立练习库进行。A 开启事务并按主键锁定行，B 开启事务更新同一行，观察等待。A 回滚后观察 B，最后在 B 也回滚。',"""SELECT @@transaction_isolation;
START TRANSACTION;
SELECT qty FROM stock WHERE sku=1 FOR UPDATE;
-- 另一个连接更新同一行，观察等待，再回到这里
ROLLBACK;""",'innodb-transaction-isolation-levels',"""事务边界|同一事务内两步扣款只完成了一步且尚未提交，如何取消？|ROLLBACK/COMMIT/再开一个事务|A|回滚可以撤销该事务尚未提交的 InnoDB 数据变更。
部分撤销|已做 A，设保存点 p，又做 B。如何保留 A 只撤销 B？|COMMIT/ROLLBACK TO SAVEPOINT p/直接关闭连接|B|回到保存点后仍需显式决定提交或回滚。
默认隔离|没有改动默认配置时 InnoDB 使用哪个隔离级别？|READ UNCOMMITTED/SERIALIZABLE/REPEATABLE READ|C|实际值可以查询 @@transaction_isolation。
一致性读|在可重复读事务内，普通快照读通常在哪次建立一致性视图？|第一次普通一致性读/服务器安装时/每次提交之后自动为下一事务创建|A|显式 WITH CONSISTENT SNAPSHOT 另有语义。普通场景下同一事务后续快照读复用该视图。
读已提交|在 READ COMMITTED 下两次一致性读之间，另一个事务提交了更新，第二次读会怎样？|永远沿用初次快照/可以看到已经提交的新值/一定会死锁|B|该级别每次一致性读取得新快照。
加锁读|事务内准备修改查到的库存行，用什么语句申请排他锁？|普通 SELECT/SHOW TABLES/SELECT ... FOR UPDATE|C|锁定读取应配合明确事务边界，尽快提交或回滚。
死锁处理|事务因死锁被回滚后，应用更合理的做法是什么？|在有限次数内重试完整事务，并统一加锁顺序/只重试最后一个字符/永久延长事务|A|重试需考虑幂等性。短事务和一致的加锁顺序能降低死锁概率。
隐式提交|MySQL 普通持久表的 ALTER TABLE 对当前事务有什么影响？|自动变为临时表/可能造成隐式提交/与普通 UPDATE 一样可随意回滚|B|许多 DDL 会隐式提交。结构迁移要单独规划与验证。""")

quiz('视图与存储程序','视图为查询命名。存储过程通过 CALL 调用，存储函数可用于表达式。触发器响应行级变更，事件调度器按时间安排任务。\nDELIMITER 是 mysql 客户端指令，用于把含有内部语句分号的完整定义交给服务器。离线编辑器不执行这些定义。',"""DELIMITER //
CREATE PROCEDURE buyer_total(IN uid INT)
BEGIN
  SELECT COALESCE(SUM(amount),0) AS gmv FROM orders
  WHERE user_id=uid AND status='已完成';
END//
DELIMITER ;
CALL buyer_total(7);""",'stored-objects',"""复用报表|多个报表都需要相同的筛选规则，希望像表一样查询，选哪种对象？|普通视图/唯一索引/保存点|A|视图让调用者复用同一份查询定义。
视图与数据|基础表有新数据，普通视图再次查询时会怎样？|永久冻结创建时的数据/按可见数据重新得到查询结果/基础表自动清空|B|普通视图存储定义，结果还取决于事务可见性。
调用过程|已创建 buyer_total(IN uid INT)，传入 7 如何调用？|SHOW buyer_total(7)/SELECT TABLE buyer_total/CALL buyer_total(7)|C|CALL 用于调用存储过程，IN 表示输入参数。
返回标量|要在 SELECT 表达式中使用自己定义的标量计算，适合什么？|存储函数/定时事件/普通索引|A|存储函数通过 RETURN 给出一个值。
触发时机|想在每行插入前规范新值，选哪种触发器？|AFTER DELETE/BEFORE INSERT/AFTER UPDATE|B|BEFORE INSERT 中可以按规则设置 NEW 的字段值。
更新记录|在 UPDATE 触发器中，修改前后的行分别如何称呼？|LEFT 与 RIGHT/FIRST 与 LAST/OLD 与 NEW|C|OLD 用于旧行值，NEW 用于新行值。
计划任务|需要数据库周期性刷新汇总表，首先了解哪个功能？|Event Scheduler/DISTINCT/UNION ALL|A|定时事件依赖调度器状态，还应考虑重复执行与失败日志。
分隔符|mysql 客户端里的 DELIMITER 主要用于什么？|更改表的字符集/让客户端正确识别存储程序结束处/永久修改 SQL 语法|B|它由客户端处理，不应作为普通 SQL 发给驱动。""")

quiz('工程实践与维护','连接真实 MySQL 时先确认当前数据库、版本和会话模式。开发、测试与生产应隔离。为练习选择专用数据库。\n变更前记录基线，准备可恢复的备份，在独立环境演练恢复。主从复制用于传递变更，不能代替可回溯的独立备份。读写分离需要考虑延迟。',"""SELECT VERSION(), DATABASE(), @@sql_mode;
SHOW TABLES;
SHOW CREATE TABLE orders;
SHOW INDEX FROM orders;""",'backup-and-recovery',"""确认位置|在执行表操作前检查当前数据库，用哪个函数？|COUNT(*)/DATABASE()/NOW()|B|没有选定数据库时可能返回 NULL。
字段定义|想查看真实建表语句、键和字符集，应使用什么？|SHOW CREATE TABLE orders/SELECT COUNT(*) FROM orders/USE orders|A|可对照 DDL 确认实际表结构。
分组报错|启用 ONLY_FULL_GROUP_BY 后，非分组字段没有函数依赖且未被聚合，怎样处理？|忽略错误/只加 LIMIT/明确业务粒度，调整分组或使用有意义的聚合|C|选择任意一行的值很可能误导报表。
迁移验证|迁移了订单表，只核对总行数够吗？|还应对账分组金额、缺失关系、键和样本/只看表名即可/总数相同就保证所有值一致|A|多种交叉验证可以发现错列和重复抵消。
备份有效性|如何验证一份备份可用？|看文件名/在隔离环境实际恢复并核对/只确认文件非空|B|恢复演练能同时验证内容、依赖和恢复时间。
逻辑备份|哪个程序可导出表结构与数据为逻辑备份？|EXPLAIN/SHOW INDEX/mysqldump|C|逻辑导出便于检查与迁移，大库还需评估恢复耗时。
读写分离|刚写入主库，立即从异步副本读取却看不到，首先考虑什么？|复制延迟/字段名太短/订单号太大|A|需要立即读到写入结果的场景可按需求走主库读取。
慢查询分析|某报表越来越慢，先做哪一步？|重写全部应用/用代表性参数收集执行计划、耗时与扫描量/随意添加很多索引|B|先定位主要成本，再按相同口径比较优化前后。""")
lesson('结业项目 · 经营复盘','综合项目','假设你接手一家订阅业务。先检查数据质量，再从商品、客户生命周期和渠道三个角度解释收入。每一步都写成可独立复跑的查询。\n以 2026-11-17 为观察截止日。成交只计已完成，每笔订单一件商品。思考题：日留存能说明用户连续使用产品吗？活动数据和成交数据有什么差别？',"""SELECT COUNT(*) AS orders,
       COUNT(DISTINCT user_id) AS buyers
FROM orders WHERE status='已完成';""",'window-functions',"""校验时间线|用一行返回订单总数、找不到用户的订单数、下单早于注册的订单数。|订单放在左侧，两个异常分别用条件求和。|SELECT COUNT(*),SUM(CASE WHEN u.user_id IS NULL THEN 1 ELSE 0 END),SUM(CASE WHEN o.create_date<u.register_date THEN 1 ELSE 0 END) FROM orders o LEFT JOIN users u ON o.user_id=u.user_id|总数要与源表相同，两项异常都应为零。
!渠道成交漏斗|按注册人数降序，返回渠道、注册人数、至少成交一次的人数、至少成交两次的人数。|先把已完成订单聚合到用户，再左连接。|WITH x AS (SELECT user_id,COUNT(*) AS n FROM orders WHERE status='已完成' GROUP BY user_id) SELECT u.channel,COUNT(*),COUNT(x.user_id),SUM(CASE WHEN x.n>=2 THEN 1 ELSE 0 END) FROM users u LEFT JOIN x ON x.user_id=u.user_id GROUP BY u.channel ORDER BY COUNT(*) DESC|每个渠道的人数应当逐级不增。
首单商品|输出首笔成交的商品名和对应买家数。每人只算一次，同日取订单号最小者。|窗口内按用户分区，先选序号 1，再聚合。|WITH r AS (SELECT product,ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY create_date,order_id) AS rn FROM orders WHERE status='已完成') SELECT product,COUNT(*) FROM r WHERE rn=1 GROUP BY product|各商品人数之和应等于买家总数。
第二单间隔|每位复购买家返回用户编号、首单到第二笔成交的间隔天数。同日按订单号升序。|同一窗口下计算 ROW_NUMBER 和 LAG。|WITH r AS (SELECT user_id,ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY create_date,order_id) AS rn,DATEDIFF(create_date,LAG(create_date) OVER(PARTITION BY user_id ORDER BY create_date,order_id)) AS gap_days FROM orders WHERE status='已完成') SELECT user_id,gap_days FROM r WHERE rn=2|同一天复购的间隔应为零。
!同期群分析|注册至 11 月 10 日的用户按注册月升序，输出 YYYY-MM、人数、注册后第 7 天有成交的人数和对应百分数，保留两位。|先保证每位用户在分母里仅出现一次。|SELECT DATE_FORMAT(u.register_date,'%Y-%m') AS ym,COUNT(DISTINCT u.user_id),COUNT(DISTINCT o.user_id),ROUND(100.0*COUNT(DISTINCT o.user_id)/COUNT(DISTINCT u.user_id),2) FROM users u LEFT JOIN orders o ON o.user_id=u.user_id AND o.status='已完成' AND DATEDIFF(o.create_date,u.register_date)=7 WHERE u.register_date<='2026-11-10' GROUP BY ym ORDER BY ym|不同月份的分子分母分别求和应与第 14 课第 24 题一致。
!利润贡献|只看有成交的商品，按毛利降序输出商品名、成交额、成本总额、毛利、毛利率百分数，保留两位。|一单一件，毛利率用总毛利除以总成交额。|SELECT o.product,SUM(o.amount),SUM(p.cost),SUM(o.amount-p.cost) AS profit,ROUND(SUM(o.amount-p.cost)*100.0/SUM(o.amount),2) FROM orders o JOIN products p ON p.product=o.product WHERE o.status='已完成' GROUP BY o.product ORDER BY profit DESC|总额比率不能用单笔比率简单平均替代。
跨月复购|返回 2026 年 10 月、11 月都有成交的用户编号与这两个月合计成交额。|过滤时间后，要求不同成交月份数为 2。|SELECT user_id,SUM(amount) FROM orders WHERE status='已完成' AND create_date>='2026-10-01' AND create_date<'2026-12-01' GROUP BY user_id HAVING COUNT(DISTINCT MONTH(create_date))=2
客户价值表|每位成交买家输出用户编号、距截止日的最近成交天数、累计成交次数、累计成交额。|按用户分组，用截止日减去最后一次成交日期。|SELECT user_id,DATEDIFF('2026-11-17',MAX(create_date)),COUNT(*),SUM(amount) FROM orders WHERE status='已完成' GROUP BY user_id|这三项分别代表 RFM 的最近一次消费、消费频率和消费金额。尝试按业务周期划分沉默用户。""")
