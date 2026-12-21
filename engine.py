"""本地练习台。每次执行使用全新的内存数据库。"""
import sqlite3 as sq
from contextlib import closing
from datetime import date
from collections import Counter
from functools import lru_cache
from decimal import Decimal, ROUND_HALF_UP
import calendar, re, time, json, math
from reading import library
from course import ROOT, TASKS, LESSONS

def script(name):
    return (ROOT/'sql'/name).read_text('utf8')

TABLES = dict(users='用户', orders='订单', products='商品目录', staff='员工', leads='销售线索', stock='库存', profiles='用户档案')
EXPLAIN = {
    'users':'用户编号 姓名 城市 注册渠道 注册日期',
    'orders':'订单号 用户编号 商品 金额 订单状态 下单日期',
    'products':'商品 品类 价格 成本','staff':'员工编号 姓名 部门 主管编号 工资 奖金',
    'leads':'线索编号 邮箱 城市 评分 渠道批次','stock':'商品编号 品名 库存 单价','profiles':'用户编号 JSON档案'
}
CORE = """CREATE TABLE users(user_id INT PRIMARY KEY,user_name VARCHAR(20) NOT NULL,city VARCHAR(10) NOT NULL,channel VARCHAR(20) NOT NULL,register_date DATE NOT NULL);
CREATE TABLE orders(order_id INT PRIMARY KEY,user_id INT NOT NULL,product VARCHAR(20) NOT NULL,amount REAL NOT NULL,status VARCHAR(10) NOT NULL,create_date DATE NOT NULL);
CREATE INDEX idx_user ON orders(user_id);
CREATE INDEX idx_date ON orders(create_date);
"""
SEED = CORE + script('02_seed.sql') + script('04_lab.sql').replace('DECIMAL(10,2)','REAL')
# 增加边界样本，检验写死答案、空集与并列情况。
EXTRA = """
INSERT INTO users VALUES(71,'叶文','厦门','朋友推荐','2026-10-31'),(72,'王夏','无锡','广告投放','2026-10-20');
INSERT INTO orders VALUES (5011,71,'会员周卡',10,'已完成','2026-11-01'),(5012,71,'会员月卡',30,'已完成','2026-11-07'),
(5013,71,'会员月卡',30,'已完成','2026-11-07'),(5014,7,'高级套餐',498,'已取消','2026-11-14');
INSERT INTO staff VALUES(10,'苏希','运营',6,14500,100);
INSERT INTO leads VALUES(11,'   ','南京',70,'SEO-2026-12');
INSERT INTO profiles VALUES(7,'{"plan":"pro","days":31,"tags":["BI"]}');
"""
def split_part(s,sep,k):
    parts=s.split(sep) if sep else []
    return sep.join(parts[:k] if k>0 else parts[k:]) if k else ''
def month_end(d):
    x=date.fromisoformat(d)
    return x.replace(day=calendar.monthrange(x.year,x.month)[1]).isoformat()
def jlen(x):
    return len(x) if isinstance(x,(list,dict)) else 1
def json_length(s,path='$'):
    value=json.loads(s)
    if path!='$':
        for k in path.removeprefix('$.').split('.'):
            if not isinstance(value,dict) or k not in value: return None
            value=value[k]
    return jlen(value)
def round_safe(n,d=0):
    if abs(int(d))>20: raise ValueError('precision')
    return float(Decimal(str(n)).quantize(Decimal('1').scaleb(-int(d)),rounding=ROUND_HALF_UP))

FUNCTIONS = {
 'DATE_FORMAT':(2, lambda d,f:date.fromisoformat(d).strftime(f.replace('%i','%M'))),
 'DATEDIFF':(2,lambda a,b:(date.fromisoformat(a)-date.fromisoformat(b)).days),
 'YEAR':(1,lambda d:date.fromisoformat(d).year),'MONTH':(1,lambda d:date.fromisoformat(d).month),
 'WEEKDAY':(1,lambda d:date.fromisoformat(d).weekday()),'DAY':(1,lambda d:date.fromisoformat(d).day),
 'LAST_DAY':(1,month_end),'CHAR_LENGTH':(1,lambda s:len(str(s))),
 'LENGTH':(1,lambda s:len(str(s).encode('utf8'))),'SUBSTRING_INDEX':(3,split_part),
 'CONCAT':(-1,lambda *v:''.join(map(str,v))),'LEAST':(-1,min),'GREATEST':(-1,max),
 'ROUND':(-1,round_safe),'JSON_LENGTH':(-1,json_length),'JSON_UNQUOTE':(1,lambda x:str(x))
}
def nullable(fn):
    return lambda *args:None if None in args else fn(*args)

@lru_cache(maxsize=2)
def template(extra):
    with closing(sq.connect(':memory:')) as db:
        db.executescript(SEED+(EXTRA if extra else ''))
        return db.serialize()

def connect(extra=False):
    c=sq.connect(':memory:',isolation_level=None)
    c.deserialize(template(extra))
    for name,(n,fn) in FUNCTIONS.items():
        c.create_function(name,n,nullable(fn))
    c.create_function('IF',3,lambda cond,a,b:a if cond else b)
    c.execute('PRAGMA temp_store=MEMORY')
    c.execute('PRAGMA foreign_keys=ON')
    c.execute('PRAGMA max_page_count=2048')
    c.setlimit(sq.SQLITE_LIMIT_LENGTH,300000)
    c.setlimit(sq.SQLITE_LIMIT_COLUMN,100)
    c.setlimit(sq.SQLITE_LIMIT_SQL_LENGTH,32000)
    c.setlimit(sq.SQLITE_LIMIT_ATTACHED,0)
    return c

def authorize(action,p1,p2,*unused):
    if action in (sq.SQLITE_ATTACH,sq.SQLITE_DETACH,sq.SQLITE_PRAGMA,sq.SQLITE_CREATE_VTABLE,sq.SQLITE_DROP_VTABLE):
        return sq.SQLITE_DENY
    if action==sq.SQLITE_FUNCTION and p2.lower() in ('load_extension','readfile','writefile'):
        return sq.SQLITE_DENY
    return sq.SQLITE_OK

TOKENS = re.compile(r"""'(?:''|[^'])*'|"(?:""|[^"])*"|`[^`]*`|--[^\n]*|#[^\n]*|/\*.*?\*/""",re.S)
def translate(sql):
    # 不改写引号内的文本。MySQL 的 / 对整数同样做实数除法。
    tokens=[]
    def save(m):
        s=m[0]
        if s.startswith(('--','#','/*')): return ' '
        tokens.append(s)
        return '\x01'+str(len(tokens)-1)+'\x02'
    sql=TOKENS.sub(save,sql)
    sql=sql.translate(str.maketrans('，；（）　',',;() '))
    sql=re.sub(r'\bSTART\s+TRANSACTION\b','BEGIN',sql,flags=re.I)
    sql=sql.replace('/',' * 1.0 / ')
    return re.sub('\x01([0-9]+)\x02',lambda m:tokens[int(m[1])],sql)

def statements(sql):
    last=0
    for i,ch in enumerate(sql):
        if ch==';' and sq.complete_statement(sql[last:i+1]):
            item=sql[last:i].strip()
            if item: yield item
            last=i+1
    if sql[last:].strip(): yield sql[last:].strip()

def result(cur):
    if cur.description is None: return [],[]
    cols=[d[0] for d in cur.description]
    rows=[]
    size=0
    for row in cur:
        if any(isinstance(x,bytes) or isinstance(x,float) and not math.isfinite(x) for x in row):
            raise ValueError('请返回普通数值或文本。')
        size+=sum(len(str(v)) for v in row)
        if len(rows)>=1000 or size>400000: raise ValueError('结果较大，请用 LIMIT 或聚合将结果控制在 1000 行内。')
        rows.append(row)
    return cols,rows

def verify(c,check):
    if not check.startswith('@'): return result(c.execute(check))
    kind,name=check.split()
    meta=c.execute('SELECT type,tbl_name FROM sqlite_master WHERE name=? COLLATE NOCASE',(name,)).fetchone()
    if not meta: raise ValueError('请检查对象是否正确创建，要求的名称是 '+name+'。')
    if kind=='@table' and meta[0]=='table':
        info=c.execute('PRAGMA table_info('+name+')')
        return ['字段','类型','非空','默认值','主键顺序'],[(x[1].lower(),x[2].upper().replace(' ',''),int(bool(x[3] or x[5])),x[4],x[5]) for x in info]
    if kind=='@index' and meta[0]=='index':
        idx=next(r for r in c.execute('PRAGMA index_list(orders)') if r[1].lower()==name) if meta[1].lower()=='orders' else None
        if not idx: raise ValueError('索引需要建在 orders 表上。')
        return ['表','唯一','位置','字段'],[(meta[1],idx[2],x[0],x[2]) for x in c.execute('PRAGMA index_info('+name+')')]
    if meta[0]=={'@view':'view','@copy':'table'}.get(kind):
        return result(c.execute('SELECT * FROM '+name))
    raise ValueError('请检查所建对象的类型。')

def execute(sql,task=None,extra=False):
    if not isinstance(sql,str) or not sql.strip() or len(sql)>16000 or any(t in sql for t in ('\x00','\x01','\x02')):
        raise ValueError('请填写一段有效 SQL，最多 16000 字。')
    commands=list(statements(translate(sql)))
    if not commands or len(commands)>20: raise ValueError('每次可以执行 1 到 20 条语句。')
    if task and task['kind']!='change' and (len(commands)!=1 or not re.match(r'^(SELECT|WITH)\b',commands[0],re.I)):
        raise ValueError('查询题请提交一条 SELECT 或 WITH 查询。多语句可用「运行」实验。')
    if task and task['kind']=='ordered':
        depth=0
        for part in re.findall(r'[(]|[)]|\bORDER\s+BY\b',TOKENS.sub(' ',commands[0]),re.I):
            if part=='(': depth+=1
            elif part==')': depth-=1
            elif not depth: break
        else:
            raise ValueError('本题要求有序输出，请在最外层使用 ORDER BY 明确排序。')
    with closing(connect(extra)) as c:
        end=time.monotonic()+1.5
        c.set_progress_handler(lambda: time.monotonic()>end,2000)
        c.set_authorizer(authorize)
        for cmd in commands:
            if re.fullmatch('SHOW\\s+TABLES',cmd,re.I):
                cmd="SELECT name AS tables FROM sqlite_master WHERE type='table' ORDER BY name"
            cols,rows=result(c.execute(cmd))
        if task and task['check']:
            if task['id'] in ('12-07','12-08'):
                words=' '.join(cmd.upper().split()[0] for cmd in commands)
                if not words.startswith('BEGIN ') or not words.endswith(' COMMIT') or c.in_transaction:
                    raise ValueError('请从 START TRANSACTION 开始并以 COMMIT 结束。')
                if task['id']=='12-08' and 'SAVEPOINT DELETE ROLLBACK' not in words:
                    raise ValueError('请按题意设置保存点、删除并回滚。')
            c.set_authorizer(None)
            cols,rows=verify(c,task['check'])
        if not cols: return ['本次影响行数'],[(c.total_changes,)]
        return cols,rows

def norm(row):
    return tuple(round(x,6) if isinstance(x,float) else x for x in row)

@lru_cache(maxsize=500)
def expected(qid,extra=False):
    task=TASKS[qid]
    return execute(task['sql'],task,extra)

def compare(task,got,extra=False):
    columns,raw=got
    target,ans=expected(task['id'],extra)
    if len(columns)!=len(target): return f'当前有 {len(columns)} 列，需要 {len(target)} 列。请对照题目的输出字段。'
    if task['check'].startswith(('@view','@copy')) and [x.lower() for x in columns]!=target:
        return '列名或列顺序不符，注意使用 AS 定义别名。'
    if len(raw)!=len(ans): return f'得到了 {len(raw)} 行，预期 {len(ans)} 行。请检查筛选条件、连接或去重。'
    have,want=list(map(norm,raw)),list(map(norm,ans))
    if Counter(have)!=Counter(want):
        diff=next(iter((Counter(have)-Counter(want)).keys()))
        return '有数据不符，请检查列顺序、计算和重复行。多出的记录为 '+str(diff)[:120]
    if task['kind']=='ordered' or task['check'].startswith(('@table','@index')):
        key={'1-11':2,'3-12':3,'14-02':3,'14-03':3}.get(task['id'])
        if key is not None:
            have,want=([r[key] for r in group] for group in (have,want))
        if have!=want: return '记录正确，排列顺序不同。检查 ORDER BY 的字段和方向。'
    return ''

def explain(e):
    msg=str(e)
    for part,why in [('no such column','找不到字段，检查列名、别名及字符串引号。'),('no such table','数据表不存在。请在「数据表」确认拼写。'),('syntax error','语法有误，检查关键字、逗号或括号。'),('incomplete input','语句还没写完整，请检查末尾的条件或括号。'),('ambiguous column','多张表中存在同名字段，请补上表别名。'),('misuse of aggregate','聚合条件通常要放在 HAVING 中。'),('no such function','离线引擎未识别此函数。可查阅手册或在原生 MySQL 里验证。'),('interrupted','执行已超时。检查递归终止条件和连接条件。'),('UNIQUE constraint','主键或唯一键发生重复。'),('CHECK constraint','数据不满足字段取值约束。')]:
        if part in msg: return why+'  '+msg
    return msg[:240]

def evaluate(key,sql,submit):
    task=TASKS[key]
    if task['kind']=='quiz':
        ok=sql==task['sql']
        return dict(ok=ok,message='回答正确。' if ok else '还差一点，再想想。',rows=[],columns=[])
    try:
        got=execute(sql,task if submit or task['kind']=='change' else None)
        msg=compare(task,got) if submit else ''
        if submit and not msg and task['kind']!='change':
            try:
                if compare(task,execute(sql,task,True),True): msg='当前数据通过，但换一组样本后结果不一致。请检查边界、去重、并列或固定值。'
            except (ValueError,sq.Error): msg='换一组样本后查询失败，请检查边界情况。'
        return dict(ok=not msg,message=msg or ('验证通过，结果与参考答案一致。' if submit else '运行完成。提交后可检查答案。'),columns=got[0],rows=got[1])
    except (ValueError,sq.Error,OverflowError) as e:
        return dict(ok=False,message=explain(e),columns=[],rows=[])

def catalog():
    tables=[]
    with closing(connect()) as db:
        for name,label in TABLES.items():
            info=db.execute('PRAGMA table_info('+name+')')
            fields=[(r[1],('DECIMAL(10,2)' if r[2]=='REAL' else r[2]),txt,bool(r[5])) for r,txt in zip(info,EXPLAIN[name].split(),strict=True)]
            tables.append(dict(name=name,label=label,fields=fields,count=db.execute('SELECT COUNT(*) FROM '+name).fetchone()[0],sample=db.execute('SELECT * FROM '+name+' LIMIT 4').fetchall()))
    for q in TASKS.values():
        if q['kind']=='quiz': continue
        cols,rows=expected(q['id'])
        q['columns']=[name if '(' not in name else f'计算列 {i}' for i,name in enumerate(cols,1)]
        q['count']=len(rows)
        q['tables']=[t for t in TABLES if re.search(r'\b'+t+r'\b',q['sql'],re.I)]
        if q['kind']=='change': q['tables']=q['tables'] or ['stock']
    return dict(lessons=LESSONS,tables=tables,reading=library())
