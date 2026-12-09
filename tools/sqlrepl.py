# -*- coding: utf-8 -*-
"""
sqlrepl.py —— SQL 练习控制台（MySQL）

用法：
    python tools/sqlrepl.py                 # 连默认库 practice
    python tools/sqlrepl.py --db other_db   # 连别的库
    python tools/sqlrepl.py --port 3306     # 端口不同时指定

特性：
  · 输入 SQL 回车即可执行，遇到分号或多行输入也支持（空行提交）
  · 自动修正中文全角字符：全角空格、全角括号逗号、弯引号等
  · 报错时打印「实际发送的 SQL」与「前 24 字节 hex」，便于定位不可见字符
  · 中文对齐：按东亚宽度计算列宽
  · 内置命令：.tables  .schema  .counts  .help  .quit

配置优先级：命令行参数 > 环境变量 > 默认值
    环境变量：PRACTICE_HOST / PRACTICE_PORT / PRACTICE_USER / PRACTICE_DB / MYSQL_BIN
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

C_DIM = '\033[2m'
C_OK = '\033[32m'
C_ERR = '\033[31m'
C_WARN = '\033[33m'
C_HL = '\033[36m'
C_OFF = '\033[0m'

if not sys.stdout.isatty():
    C_DIM = C_OK = C_ERR = C_WARN = C_HL = C_OFF = ''

# ------------------------------------------------------------------ 配置
DEFAULT_MYSQL = os.path.join(os.environ.get('USERPROFILE', ''), 'mysql', 'bin', 'mysql.exe')

KEYWORDS = [
    'select', 'insert', 'update', 'delete', 'show', 'describe', 'desc', 'explain',
    'use', 'with', 'create', 'drop', 'alter', 'truncate', 'set',
]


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
    '\u3000': ' ',      # 全角空格
    '\u00a0': ' ',      # 不换行空格
    '\u2018': "'", '\u2019': "'", '\u201b': "'",   # 弯单引号
    '\u201c': '"', '\u201d': '"', '\u201e': '"',   # 弯双引号
    '\u2013': '-', '\u2014': '-',                  # 短/长破折号
    '\u2026': '...',                               # 省略号
    '\u3002': '.',                                 # 全角句号
    '\u3001': ',',                                 # 全角顿号
    '\u200b': '', '\u200c': '', '\u200d': '',
    '\ufeff': '', '\u200e': '', '\u200f': '',
}


def sanitize(text):
    """把常见的中文全角 / 不可见字符替换成 ASCII，返回 (新文本, 替换次数, 说明列表)"""
    notes = []
    out = []
    n = 0
    for ch in text:
        if ch in FULL2ASCII:
            out.append(FULL2ASCII[ch])
            n += 1
            if len(notes) < 5:
                notes.append(f'{ch!r} → {FULL2ASCII[ch]!r}（全角转半角）')
            continue
        if ch in EXTRA:
            rep = EXTRA[ch]
            out.append(rep)
            n += 1
            if len(notes) < 5:
                notes.append(f'{ch!r} → {rep!r}')
            continue
        out.append(ch)
    return ''.join(out), n, notes


def check_keyword(sql):
    """检查首词是否是 SQL 关键字，拼错时给出提示"""
    m = re.match(r'\s*([A-Za-z_]+)', sql)
    if not m:
        return None
    word = m.group(1).lower()
    if word in KEYWORDS:
        return None
    guess = difflib.get_close_matches(word, KEYWORDS, n=1, cutoff=0.6)
    return word, (guess[0] if guess else None)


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
    """解析 `mysql --table` 的输出为 (header, rows)"""
    lines = [ln for ln in text.splitlines() if ln.strip()]
    lines = [ln for ln in lines if not ln.startswith('+')]
    if not lines:
        return None, []
    header = [c.strip() for c in lines[0].split('|')[1:-1]]
    rows = []
    for ln in lines[1:]:
        parts = [c.strip() for c in ln.split('|')[1:-1]]
        if parts:
            rows.append(parts)
    return header, rows


# ------------------------------------------------------------------ 执行
class Repl:
    def __init__(self, mysql_bin, host, port, user, database, password):
        self.mysql = mysql_bin
        self.host = host
        self.port = str(port)
        self.user = user
        self.db = database
        self.password = password
        self.count = 0

    def run(self, sql):
        cmd = [self.mysql, '-h', self.host, '-P', self.port, '-u', self.user,
               '--default-character-set=utf8mb4', '--table', '-D', self.db]
        if self.password:
            cmd.append('-p' + self.password)
        env = os.environ.copy()
        if self.password:
            env['MYSQL_PWD'] = self.password
        return subprocess.run(cmd, input=sql.encode('utf-8'),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)

    def execute(self, sql):
        self.count += 1
        proc = self.run(sql)
        out = proc.stdout.decode('utf-8', 'replace')
        err = proc.stderr.decode('utf-8', 'replace')

        if proc.returncode != 0 or 'ERROR' in err:
            print(f'\n{C_ERR}✗ 执行出错{C_OFF}')
            if err.strip():
                print(f'{C_DIM}{err.strip()}{C_OFF}')
                near = re.search(r"near '(.+?)'", err, re.S)
                if near:
                    token = near.group(1).strip().split()[0] if near.group(1).strip() else ''
                    print(f'  {C_WARN}提示{C_OFF}：报错位置附近是 {C_HL}{token}{C_OFF}')
                    print(f'  {C_DIM}先看这个单词本身是否拼写正确（最常见：select 拼成 slect）。{C_OFF}')
            print(f'  {C_DIM}实际发送：{sql.strip()!r}{C_OFF}')
            print(f'  {C_DIM}前 24 字节：{sql.encode("utf-8")[:24].hex(" ")}{C_OFF}')
            return False

        header, rows = parse_mysql_table(out)
        if header is None:
            print(f'{C_DIM}（无结果集，语句已执行）{C_OFF}')
        else:
            print()
            print_table(header, rows, limit=30)
            print(f'{C_DIM}  {len(rows)} 行{C_OFF}')
        print()
        return True

    def show_tables(self):
        return self.execute('SHOW TABLES;')

    def show_schema(self, table):
        return self.execute(f'SHOW CREATE TABLE {table};')

    def show_counts(self):
        return self.execute(
            "SELECT 'users' AS t, COUNT(*) AS n FROM users "
            "UNION ALL SELECT 'orders', COUNT(*) FROM orders;")


def banner(cfg):
    print(C_DIM + '─' * 64 + C_OFF)
    print(f'  {C_HL}SQL 练习控制台{C_OFF}   {C_DIM}库：{cfg.db}  {cfg.user}@{cfg.host}:{cfg.port}{C_OFF}')
    print(C_DIM + '─' * 64 + C_OFF)
    print(f'  {C_DIM}输入 SQL 后回车即可执行；多行输入时再敲一个空行提交。{C_OFF}')
    print(f'  {C_DIM}命令：.tables  .schema orders  .counts  .help  .quit{C_OFF}')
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

    repl = Repl(args.mysql, args.host, args.port, args.user, args.db, args.password)

    # 连通性检查
    probe = repl.run('SELECT 1;')
    if probe.returncode != 0:
        msg = probe.stderr.decode('utf-8', 'replace').strip()
        print(f'{C_ERR}✗ 连不上数据库{C_OFF}\n  {msg}\n')
        print(f'  {C_DIM}排查顺序：{C_OFF}')
        print(f'   1) MySQL 是否已启动（Windows 可看任务管理器里有没有 mysqld）')
        print(f'   2) 端口是否正确：当前用 {args.port}')
        print(f'   3) 库是否已建：先执行 tools/init_db.ps1')
        print(f'   4) 换参数重试：python tools/sqlrepl.py --port 3306')
        return 1

    banner(args)
    buf = []
    while True:
        prompt = f'{C_OK}sql>{C_OFF} ' if not buf else f'{C_DIM} ...>{C_OFF} '
        try:
            line = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print('\n再见。')
            return 0

        stripped = line.strip()

        if not buf and stripped.startswith('.'):
            if stripped in ('.quit', '.exit', '.q'):
                print(f'本次共执行 {repl.count} 条语句。')
                return 0
            if stripped == '.help':
                print('  .tables            列出当前库的表')
                print('  .schema orders     查看表结构')
                print('  .counts            快速核对两张表的行数')
                print('  .quit              退出')
                print('  直接输入 SQL 回车即可执行；多行输入时再敲空行提交。')
                print()
                continue
            if stripped == '.tables':
                repl.show_tables()
                continue
            if stripped == '.counts':
                repl.show_counts()
                continue
            if stripped.startswith('.schema'):
                parts = stripped.split()
                repl.show_schema(parts[1] if len(parts) > 1 else 'orders')
                continue
            print(f'{C_WARN}未知命令：{stripped}（.help 看可用命令）{C_OFF}')
            continue

        if not stripped and not buf:
            continue

        # 先清洗再判断是否以分号结束，这样全角「；」也能正确提交
        line_clean, line_replaced, line_notes = sanitize(line)

        if not line_clean.strip() and buf:
            sql = '\n'.join(buf)
            buf = []
            pending = True
        else:
            buf.append(line_clean)
            sql = '\n'.join(buf)
            if not sql.rstrip().endswith(';'):
                continue
            buf = []
            pending = False
        _ = pending

        clean, replaced, notes = sanitize(sql)
        replaced += line_replaced
        notes = line_notes + notes
        if replaced:
            print(f'{C_WARN}⚠ 已自动修正 {replaced} 个全角/不可见字符：{C_OFF}')
            for nt in notes[:5]:
                print(f'   {C_DIM}{nt}{C_OFF}')

        bad = check_keyword(clean)
        if bad:
            word, guess = bad
            hint = f'，是不是想写 {C_HL}{guess}{C_OFF}' if guess else ''
            print(f'{C_WARN}⚠ 语句开头 "{word}" 不是 SQL 关键字{hint}{C_OFF}')

        if not clean.strip().rstrip(';').strip():
            continue
        repl.execute(clean if clean.rstrip().endswith(';') else clean + ';')


if __name__ == '__main__':
    sys.exit(main())
