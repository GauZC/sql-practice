# -*- coding: utf-8 -*-
"""
sqlrepl.py —— SQL 练习控制台（MySQL）

用法：
    python tools/sqlrepl.py
    python tools/sqlrepl.py --db other_db --port 3306

特性：
  · 题目内置：.ex 看有哪些课，.ex 1 看第 1 课全部题目，.q 1-05 看单题
  · 答案内置：.ans 1-05 看单题答案，.ans 1-01..1-05 看一段
  · 输入 SQL 回车执行；多行时再敲空行提交，或输入 .cancel 放弃
  · 自动修正中文全角字符（全角空格、括号、逗号、冒号、弯引号）
  · 报错时直白指出问题：分号写成冒号、多条语句挤在一起、关键字拼错、
    引号没闭合、列名/表名不存在
  · 中文对齐：按东亚宽度计算列宽

命令一览：
    .ex                 列出全部练习课
    .ex 1               展开第 1 课题目
    .q 1-05             查看某一道题
    .ans 1-05           查看该题答案
    .ans 1-01..1-05     查看一段答案
    .tables  .schema orders  .counts  .help  .cancel  .quit
"""
import argparse
import difflib
import os
import re
import subprocess
import sys
import unicodedata

# ------------------------------------------------------------------ 终端
if sys.platform == 'win32':
    try:
        os.system('chcp 65001 > nul')
    except Exception:
        pass
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

_C = sys.stdout.isatty()
C_DIM = '\033[2m' if _C else ''
C_OK = '\033[32m' if _C else ''
C_ERR = '\033[31m' if _C else ''
C_WARN = '\033[33m' if _C else ''
C_HL = '\033[36m' if _C else ''
C_OFF = '\033[0m' if _C else ''

# ------------------------------------------------------------------ 路径与配置
TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(TOOLS_DIR)
EX_DIR = os.path.join(REPO_DIR, 'exercises')
ANS_DIR = os.path.join(REPO_DIR, 'answers')

DEFAULT_MYSQL = os.path.join(os.environ.get('USERPROFILE', ''), 'mysql', 'bin', 'mysql.exe')

KEYWORDS = ['select', 'insert', 'update', 'delete', 'show', 'describe', 'desc', 'explain',
            'use', 'with', 'create', 'drop', 'alter', 'truncate', 'set']

STMT_START = re.compile(r'^\s*(select|insert|update|delete|show|describe|desc|with|use|create|drop|alter)\b', re.I)


def find_mysql():
    env = os.environ.get('MYSQL_BIN')
    if env and os.path.isfile(env):
        return env
    if os.path.isfile(DEFAULT_MYSQL):
        return DEFAULT_MYSQL
    from shutil import which
    for name in ('mysql', 'mysql.exe'):
        p = which(name)
        if p:
            return p
    return 'mysql'


# ------------------------------------------------------------------ 字符清洗
FULL2ASCII = {chr(0xFF01 + i): chr(0x21 + i) for i in range(94)}
EXTRA = {
    '\u3000': ' ', '\u00a0': ' ',
    '\u2018': "'", '\u2019': "'", '\u201b': "'",
    '\u201c': '"', '\u201d': '"', '\u201e': '"',
    '\u2013': '-', '\u2014': '-', '\u2026': '...',
    '\u3002': '.', '\u3001': ',',
    '\u200b': '', '\u200c': '', '\u200d': '',
    '\ufeff': '', '\u200e': '', '\u200f': '',
}


def sanitize(text):
    notes, out, n = [], [], 0
    for ch in text:
        if ch in FULL2ASCII:
            out.append(FULL2ASCII[ch]); n += 1
            if len(notes) < 6:
                notes.append(f'{ch!r} → {FULL2ASCII[ch]!r}（全角转半角）')
            continue
        if ch in EXTRA:
            rep = EXTRA[ch]; out.append(rep); n += 1
            if len(notes) < 6:
                notes.append(f'{ch!r} → {rep!r}')
            continue
        out.append(ch)
    return ''.join(out), n, notes


# ------------------------------------------------------------------ 输入检查（执行前）
def precheck(sql):
    """执行前能直接看出来的问题，返回提示列表"""
    hints = []
    body = sql.strip()
    if not body:
        return hints

    # 1) 行尾用了冒号
    for i, ln in enumerate(sql.splitlines(), 1):
        s = ln.rstrip()
        if s.endswith(':') and not s.endswith('::'):
            hints.append(
                f'第 {i} 行结尾是冒号「:」，不是分号「;」——'
                f'语句必须用英文分号结尾，改成 ; 就可以了。')
            break

    # 2) 多条语句挤在一起
    lines = [ln for ln in sql.splitlines() if ln.strip()]
    if len(lines) >= 2:
        starts = sum(1 for ln in lines if STMT_START.match(ln))
        if starts >= 2:
            hints.append(
                f'你一次输入了 {starts} 条语句。控制台会把这几行拼成一条发送，所以会报语法错。'
                f'请一条一条来：每条写在一行、以英文分号 ; 结尾，回车即执行。')

    # 3) 引号 / 括号没闭合
    if body.count("'") % 2 == 1:
        hints.append('单引号数量是奇数，可能少了一个 \'（字符串没闭合）。')
    if body.count('"') % 2 == 1:
        hints.append('双引号数量是奇数，可能少了一个 "。')
    if body.count('(') != body.count(')'):
        hints.append(f'括号不配对：左括号 {body.count("(")} 个，右括号 {body.count(")")} 个。')

    # 4) 开头关键字拼错
    m = re.match(r'\s*([A-Za-z_]+)', body)
    if m:
        word = m.group(1).lower()
        if word not in KEYWORDS:
            guess = difflib.get_close_matches(word, KEYWORDS, n=1, cutoff=0.6)
            if guess:
                hints.append(f'语句开头是 "{word}"，不是 SQL 关键字——是不是想写 {guess[0]}？')
            else:
                hints.append(f'语句开头是 "{word}"，不像 SQL 关键字（应以 SELECT / SHOW 等开头）。')

    # 5) 常见误用
    if re.search(r'\bselect\s+\*\s+from\s+\w+\s+where\s*$', body, re.I):
        hints.append('WHERE 后面是空的，需要给出条件，例如 WHERE city = \'杭州\'。')
    if re.search(r'=\s*null\b', body, re.I):
        hints.append('判断空值不能用 = NULL，要用 IS NULL。')

    return hints


# ------------------------------------------------------------------ 出错后的诊断
ERR_MEANING = {
    1064: '语法错误：某个词、符号或语句结构不对',
    1054: '找不到这个列名',
    1146: '表不存在',
    1065: '查询为空',
    1140: 'SELECT 里混用了聚合与非聚合列，需要 GROUP BY',
    1111: '聚合函数用在了 WHERE 里，应该用 HAVING',
    1064_1: '',
}


def error_hints(sql, err):
    hints = []
    m = re.search(r'ERROR (\d+)', err)
    code = int(m.group(1)) if m else None

    if code == 1054:
        col = re.search(r"Unknown column '([^']+)'", err)
        tbl = re.search(r'FROM\s+(\w+)', sql, re.I)
        if col:
            hints.append(f'列 "{col.group(1)}" 不存在。'
                         f'用 .schema {tbl.group(1) if tbl else "users"} 看这张表有哪些列。')
        else:
            hints.append('列名不存在，用 .schema 表名 查看字段列表。')

    elif code == 1146:
        hints.append('表不存在。用 .tables 看当前库有哪些表。')
        m2 = re.search(r"Table '([^']+)'", err)
        if m2:
            name = m2.group(1).split('.')[-1]
            near = difflib.get_close_matches(name, ['users', 'orders'], n=1, cutoff=0.5)
            if near:
                hints.append(f'你写的是 {name}，是不是想写 {near[0]}？')

    elif code == 1111:
        hints.append('聚合函数（COUNT/SUM/AVG）不能放在 WHERE 里。'
                     '先 GROUP BY 分组，再用 HAVING 过滤。')

    elif code == 1140:
        hints.append('SELECT 里既有普通列又有聚合函数时，普通列必须写进 GROUP BY。')

    elif code == 1064:
        near = re.search(r"near '(.+?)'", err, re.S)
        token = near.group(1).strip() if near else ''
        if token:
            first = token.split()[0] if token.split() else token
            if first.upper() in [k.upper() for k in KEYWORDS]:
                hints.append(f'报错位置是关键字 {first}——通常意味着它前面少了一个分号，'
                             f'或者两条语句被拼成了一条。')
            elif first in (':', '：'):
                hints.append('报错位置是冒号——语句要用分号 ; 结尾。')
            else:
                hints.append(f'报错位置附近是「{first}」，检查它前后是不是少了分号或逗号。')
        hints.append('提示：SQL 语句必须以英文分号 ; 结尾。')

    return hints


# ------------------------------------------------------------------ 展示
def dwidth(s):
    return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in s)


def pad(s, width):
    return s + ' ' * max(0, width - dwidth(s))


def print_table(header, rows, limit=None):
    cols = len(header)
    widths = [dwidth(h) for h in header]
    shown = rows if limit is None else rows[:limit]
    for r in shown:
        for i in range(min(cols, len(r))):
            widths[i] = max(widths[i], dwidth(str(r[i])))
    print('  ' + '   '.join(C_HL + pad(h, widths[i]) + C_OFF for i, h in enumerate(header)))
    print('  ' + C_DIM + '   '.join('─' * widths[i] for i in range(cols)) + C_OFF)
    for r in shown:
        print('  ' + '   '.join(pad(str(r[i]) if i < len(r) else '', widths[i]) for i in range(cols)))
    if limit is not None and len(rows) > limit:
        print(C_DIM + f'  … 共 {len(rows)} 行，只显示前 {limit} 行' + C_OFF)


def parse_mysql_table(text):
    lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith('+')]
    if not lines:
        return None, []
    header = [c.strip() for c in lines[0].split('|')[1:-1]]
    rows = []
    for ln in lines[1:]:
        parts = [c.strip() for c in ln.split('|')[1:-1]]
        if parts:
            rows.append(parts)
    return header, rows


# ------------------------------------------------------------------ 练习册加载
def lesson_label(title):
    """从标题里取干净的课程名（去掉末尾的「（20 题）」）"""
    t = title.split('　')[-1] if '　' in title else title
    return re.sub(r'（\s*\d+\s*题）\s*$', '', t).strip()


class Library:
    """解析 exercises/*.md 与 answers/*.md"""

    def __init__(self):
        self.lessons = []      # [(no, title, path, [(qid, text)])]
        self.answers = {}      # qid -> {'title':..., 'sql':[...], 'notes':[...]}
        self._load_ex()
        self._load_ans()

    def _load_ex(self):
        if not os.path.isdir(EX_DIR):
            return
        files = sorted(f for f in os.listdir(EX_DIR) if f.endswith('.md'))
        for f in files:
            m = re.search(r'第(\d+)课', f)
            no = int(m.group(1)) if m else len(self.lessons) + 1
            path = os.path.join(EX_DIR, f)
            text = open(path, encoding='utf-8').read()
            title = f
            tm = re.search(r'^#\s+(.+)$', text, re.M)
            if tm:
                title = tm.group(1).strip()
            qs = re.findall(r'^\*\*(\d-\d\d)\*\*　(.+)$', text, re.M)
            self.lessons.append((no, title, path, qs))

    def _load_ans(self):
        if not os.path.isdir(ANS_DIR):
            return
        for f in sorted(os.listdir(ANS_DIR)):
            if not f.endswith('.md'):
                continue
            text = open(os.path.join(ANS_DIR, f), encoding='utf-8').read()
            parts = re.split(r'^##\s+(\d-\d\d)　(.+)$', text, flags=re.M)
            # parts: [前言, qid, title, body, qid, title, body, ...]
            for i in range(1, len(parts) - 2, 3):
                qid, title, body = parts[i], parts[i + 1].strip(), parts[i + 2]
                sqls = re.findall(r'```sql\n(.*?)```', body, re.S)
                rest = re.sub(r'```sql\n.*?```', '', body, flags=re.S)
                notes = []
                for ln in rest.splitlines():
                    t = ln.rstrip()
                    if not t.strip():
                        continue
                    t = t.replace('**', '').replace('`', '').strip()
                    if not t or re.fullmatch(r'-{3,}', t):
                        continue
                    notes.append(t)
                self.answers[qid] = {
                    'title': title,
                    'sql': [s.rstrip() for s in sqls],
                    'notes': notes,
                }

    def lesson_of(self, qid):
        for no, title, path, qs in self.lessons:
            if any(q[0] == qid for q in qs):
                return no
        return None

    def show_lessons(self):
        if not self.lessons:
            print(f'{C_WARN}没找到 exercises 目录：{EX_DIR}{C_OFF}')
            return
        print(f'\n{C_HL}练习课（题目文件在 {EX_DIR}）{C_OFF}\n')
        for no, title, path, qs in self.lessons:
            print(f'  第 {no} 课　{lesson_label(title)}　　{C_DIM}{len(qs)} 题{C_OFF}')
        print(f'\n  看某课题目：{C_HL}.ex 1{C_OFF}')
        print(f'  看单题答案：{C_HL}.ans 1-05{C_OFF}')
        print()

    def show_lesson(self, no):
        for n, title, path, qs in self.lessons:
            if n != no:
                continue
            print(f'\n{C_HL}第 {no} 课　{lesson_label(title)}{C_OFF}　{C_DIM}{len(qs)} 题{C_OFF}\n')
            for qid, text in qs:
                text = text.replace('`', '')
                print(f'  {C_OK}{qid}{C_OFF}　{text}')
            print(f'\n  做完了看答案：{C_HL}.ans {qs[0][0]}{C_OFF}　或　'
                  f'{C_HL}.ans {qs[0][0]}..{qs[-1][0]}{C_OFF}')
            print()
            return
        print(f'{C_WARN}没有第 {no} 课。先输入 .ex 看有哪些课。{C_OFF}')

    def show_question(self, qid):
        for no, title, path, qs in self.lessons:
            for q, text in qs:
                if q == qid:
                    print(f'\n{C_OK}{q}{C_OFF}　{text.replace("`", "")}')
                    nxt = [x for x, _ in qs]
                    print(f'{C_DIM}  看答案：.ans {q}{C_OFF}\n')
                    return
        print(f'{C_WARN}没有这道题：{qid}　（题号格式如 1-05）{C_OFF}')

    def show_answer(self, arg):
        if '..' in arg:
            lo, hi = arg.split('..', 1)
            ids = [k for k in sorted(self.answers) if lo <= k <= hi]
            if not ids:
                print(f'{C_WARN}这个范围里没有答案：{arg}{C_OFF}')
                return
        else:
            if arg not in self.answers:
                print(f'{C_WARN}没有这道题的答案：{arg}{C_OFF}')
                return
            ids = [arg]
        for qid in ids:
            a = self.answers[qid]
            print(f'\n{C_HL}{qid}{C_OFF}　{a["title"]}')
            for sql in a['sql']:
                print(f'{C_DIM}  ┌' + '─' * 56 + C_OFF)
                for ln in sql.splitlines():
                    print(f'{C_DIM}  │{C_OFF} {ln}')
                print(f'{C_DIM}  └' + '─' * 56 + C_OFF)
            for nt in a['notes']:
                print(f'  {nt}')
        print()


# ------------------------------------------------------------------ 执行
class Repl:
    def __init__(self, mysql_bin, host, port, user, database, password):
        self.mysql, self.host, self.port = mysql_bin, host, str(port)
        self.user, self.db, self.password = user, database, password
        self.count = 0

    def _cmd(self):
        cmd = [self.mysql, '-h', self.host, '-P', self.port, '-u', self.user,
               '--default-character-set=utf8mb4', '--table', '-D', self.db]
        if self.password:
            cmd.append('-p' + self.password)
        return cmd

    def run(self, sql):
        env = os.environ.copy()
        if self.password:
            env['MYSQL_PWD'] = self.password
        return subprocess.run(self._cmd(), input=sql.encode('utf-8'),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)

    def execute(self, sql):
        self.count += 1
        p = self.run(sql)
        out = p.stdout.decode('utf-8', 'replace')
        err = p.stderr.decode('utf-8', 'replace')
        good = p.returncode == 0 and 'ERROR' not in err

        if not good:
            print(f'\n{C_ERR}✗ 执行失败{C_OFF}')
            msg = err.strip().splitlines()[0] if err.strip() else '（无错误信息）'
            print(f'  {msg}')
            for h in error_hints(sql, err):
                print(f'  {C_WARN}→{C_OFF} {h}')
            print(f'\n  {C_DIM}你发送的：{sql.strip()!r}{C_OFF}')
            print(f'  {C_DIM}前 24 字节：{sql.encode("utf-8")[:24].hex(" ")}{C_OFF}\n')
            return False

        header, rows = parse_mysql_table(out)
        if header is None:
            print(f'{C_DIM}  ✓ 已执行（无结果集）{C_OFF}\n')
        else:
            if not rows:
                print(f'\n  {C_WARN}结果为空（0 行）{C_OFF}　'
                      f'{C_DIM}——条件是不是太严了？{C_OFF}')
            print()
            print_table(header, rows, limit=30)
            print(f'{C_DIM}  {len(rows)} 行{C_OFF}\n')
        return True

    def show_tables(self):
        self.execute('SHOW TABLES;')

    def show_schema(self, table):
        self.execute(f'SHOW CREATE TABLE {table};')

    def show_counts(self):
        self.execute("SELECT 'users' AS t, COUNT(*) AS n FROM users "
                     "UNION ALL SELECT 'orders', COUNT(*) FROM orders;")


# ------------------------------------------------------------------ 主程序
def banner(cfg, lib):
    print(C_DIM + '─' * 64 + C_OFF)
    print(f'  {C_HL}SQL 练习控制台{C_OFF}　{C_DIM}库 {cfg.db}　{cfg.user}@{cfg.host}:{cfg.port}{C_OFF}')
    print(C_DIM + '─' * 64 + C_OFF)
    if lib.lessons:
        total = sum(len(qs) for _, _, _, qs in lib.lessons)
        print(f'  练习册：{C_OK}{len(lib.lessons)} 课 / {total} 题{C_OFF}')
        for no, title, _, qs in lib.lessons:
            print(f'    {C_OK}第 {no} 课{C_OFF} {lesson_label(title)}　{C_DIM}{len(qs)} 题{C_OFF}')
        print()
        print(f'  {C_WARN}第一次用请先输入 {C_HL}.ex 1{C_OFF}'
              f'{C_WARN} 看第 1 课的题目{C_OFF}')
    else:
        print(f'  {C_WARN}没找到练习册（{EX_DIR}）{C_OFF}')
    print()
    print(f'  {C_DIM}输入 SQL 回车执行；多行输入时再敲空行提交；'
          f'.cancel 放弃当前输入{C_OFF}')
    print(f'  {C_DIM}.ex 　.ex 1 　.q 1-05 　.ans 1-05 　'
          f'.tables 　.schema orders 　.counts 　.help 　.quit{C_OFF}')
    print()


def main():
    ap = argparse.ArgumentParser(description='SQL 练习控制台')
    ap.add_argument('--host', default=os.environ.get('PRACTICE_HOST', '127.0.0.1'))
    ap.add_argument('--port', default=os.environ.get('PRACTICE_PORT', '3307'))
    ap.add_argument('--user', default=os.environ.get('PRACTICE_USER', 'root'))
    ap.add_argument('--db', default=os.environ.get('PRACTICE_DB', 'practice'))
    ap.add_argument('--password', default=os.environ.get('PRACTICE_PASSWORD', ''))
    ap.add_argument('--mysql', default=find_mysql())
    args = ap.parse_args()

    lib = Library()
    repl = Repl(args.mysql, args.host, args.port, args.user, args.db, args.password)

    probe = repl.run('SELECT 1;')
    if probe.returncode != 0:
        msg = probe.stderr.decode('utf-8', 'replace').strip()
        print(f'{C_ERR}✗ 连不上数据库{C_OFF}\n  {msg}\n')
        print('  排查顺序：')
        print('    1) MySQL 是否启动（任务管理器里看有没有 mysqld）')
        print(f'    2) 端口是否正确：当前用 {args.port}')
        print('    3) 库是否已建：先执行 tools\\init_db.ps1')
        return 1

    banner(args, lib)
    buf = []
    continuation_shown = False

    while True:
        prompt = f'{C_OK}sql>{C_OFF} ' if not buf else f'{C_DIM} ...>{C_OFF} '
        try:
            line = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print('\n再见。')
            return 0

        if not buf and line.strip().startswith('.'):
            cmd = line.strip()
            if cmd in ('.quit', '.exit', '.q!', '.qq'):
                print(f'本次共执行 {repl.count} 条语句。')
                return 0
            if cmd == '.help':
                print('  题目相关：')
                print('    .ex               列出练习课')
                print('    .ex 1             看第 1 课全部题目')
                print('    .q 1-05           看某一道题')
                print('    .ans 1-05         看这道题的答案')
                print('    .ans 1-01..1-05   看一段答案')
                print('  数据相关：')
                print('    .tables           列出表')
                print('    .schema orders    看表结构')
                print('    .counts           核对两张表行数')
                print('  其他：')
                print('    .cancel           放弃当前多行输入')
                print('    .quit             退出')
                print()
                continue
            if cmd == '.ex':
                lib.show_lessons(); continue
            m = re.match(r'\.ex\s+(\d+)$', cmd)
            if m:
                lib.show_lesson(int(m.group(1))); continue
            m = re.match(r'\.(?:q|题目)\s+(\d-\d\d)$', cmd)
            if m:
                lib.show_question(m.group(1)); continue
            m = re.match(r'\.(?:ans|答案)\s+(\d-\d\d(?:\.\.\d-\d\d)?)$', cmd)
            if m:
                lib.show_answer(m.group(1)); continue
            if cmd == '.tables':
                repl.show_tables(); continue
            if cmd == '.counts':
                repl.show_counts(); continue
            if cmd.startswith('.schema'):
                parts = cmd.split()
                repl.show_schema(parts[1] if len(parts) > 1 else 'orders'); continue
            if cmd == '.cancel':
                print(f'{C_DIM}已清空输入。{C_OFF}'); buf = []; continuation_shown = False; continue
            print(f'{C_WARN}未知命令：{cmd}　（.help 看可用命令）{C_OFF}')
            continue

        if not line.strip() and not buf:
            continue

        clean_line, rep, notes = sanitize(line)

        if not clean_line.strip() and buf:
            sql = '\n'.join(buf)
            buf = []
            continuation_shown = False
        else:
            buf.append(clean_line)
            sql = '\n'.join(buf)
            if not sql.rstrip().endswith(';'):
                if not continuation_shown:
                    print(f'{C_DIM}  （续行：继续输入；敲空行提交；.cancel 放弃）{C_OFF}')
                    continuation_shown = True
                continue
            buf = []
            continuation_shown = False

        clean, rep2, notes2 = sanitize(sql)
        if rep + rep2:
            print(f'{C_WARN}⚠ 已自动修正 {rep + rep2} 个全角/不可见字符{C_OFF}')
            for nt in (notes + notes2)[:6]:
                print(f'   {C_DIM}{nt}{C_OFF}')

        for h in precheck(clean):
            print(f'{C_WARN}⚠ {h}{C_OFF}')

        if not clean.strip().rstrip(';').strip():
            continue
        repl.execute(clean if clean.rstrip().endswith(';') else clean + ';')


if __name__ == '__main__':
    sys.exit(main())
