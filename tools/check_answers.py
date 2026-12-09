# -*- coding: utf-8 -*-
"""校验 answers/*.md 里的每个 SQL 代码块都能执行，并打印行数"""
import glob
import io
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')

MYSQL = os.path.join(os.environ['USERPROFILE'], 'mysql', 'bin', 'mysql.exe')
BASE = os.path.dirname(os.path.abspath(__file__))


def run(sql):
    cmd = [MYSQL, '-h', '127.0.0.1', '-P', '3307', '-u', 'root',
           '--default-character-set=utf8mb4', '--table', '-D', 'practice']
    p = subprocess.run(cmd, input=sql.encode('utf-8'),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode('utf-8', 'replace'), p.stderr.decode('utf-8', 'replace')


total = 0
fail = 0

for path in sorted(glob.glob(os.path.join(BASE, '..', 'answers', '*.md'))):
    text = io.open(path, encoding='utf-8').read()
    blocks = re.findall(r'```sql\n(.*?)```', text, re.S)
    name = os.path.basename(path)
    print(f'\n===== {name}  共 {len(blocks)} 个 SQL 块 =====')
    # 用最近的标题当标签
    heads = [(m.start(), m.group(0).strip()) for m in re.finditer(r'^## .+$', text, re.M)]
    for i, sql in enumerate(blocks, 1):
        total += 1
        rc, out, err = run(sql)
        body = [ln for ln in out.splitlines() if ln.strip() and not ln.startswith('+')]
        nrows = max(0, len(body) - 1)
        ok = rc == 0 and 'ERROR' not in err
        if not ok:
            fail += 1
            print(f'  [FAIL] 块 {i}')
            print(f'         {err.strip()[:200]}')
            print(f'         SQL: {sql.strip()[:120]}')
        else:
            first = body[1] if len(body) > 1 else ''
            print(f'  [ok] 块 {i:2d}  {nrows:3d} 行   {first[:70]}')

print(f'\n合计 {total} 个 SQL 块，失败 {fail} 个')
sys.exit(1 if fail else 0)
