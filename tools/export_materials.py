"""从同一题库导出中文讲义、参考答案和 MySQL 只读脚本。"""
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import catalog,ROOT,expected
fence=chr(96)*3

def sqlblock(s):
    if '\n' not in s:
        s=re.sub(r' (FROM|WHERE|LEFT JOIN|JOIN|GROUP BY|HAVING|ORDER BY|LIMIT|UNION ALL|UNION) ',r'\n\1 ',s.replace('; ',';\n'))
    return f'{fence}sql\n{s}\n{fence}\n'

def main():
    d=catalog()
    guide=['# SQL 研习室 · 自学手册','20 课 · 200 题。可配合网页练习，完成后查阅《参考解析》。例子采用 MySQL 语法。第 15 至 19 课的例子需在原生 MySQL 中操作。','## 数据字典']
    answers=['# SQL 研习室 · 参考解析','每道题都从初始数据独立执行。答案给出一种写法。无序题的结果顺序可不同。第 12、13 课会修改数据或表结构，建议在离线练习室逐题运行。']
    queries=['-- SQL 研习室 · 只读查询。请先完成 01、02、04 的初始化。','USE mysql_study_lab;']
    for t in d['tables']:
        guide += [f"### {t['name']} · {t['label']}（{t['count']} 行）",'| 字段 | MySQL 类型 | 含义 |\n|---|---|---|\n'+'\n'.join(f"| {n} | {ty} | {desc}{'，主键' if pk else ''} |" for n,ty,desc,pk in t['fields'])]
    for unit in d['lessons']:
        section=f"## 第 {unit['no']} 课　{unit['title']}（{len(unit['tasks'])} 题）"
        guide += [section,unit['guide'].replace('\n','\n\n'),sqlblock(unit['demo']),f"[MySQL 8.4 对应章节]({unit['link']})"]
        answers.append(section)
        for t in unit['tasks']:
            k=t['id']
            title=k+'　'+t['title']
            guide += ['### '+title,t['text']]
            answers += ['### '+title,t['text']]
            if t['kind']=='quiz':
                guide.append('\n'.join(f'- {a}. {v}' for a,v in zip('ABC',t['options'])))
                answers.append('**'+t['sql']+' · '+t['options']['ABC'.index(t['sql'])]+'**')
            else:
                if t['kind']!='change':
                    guide.append('返回字段依次为 '+'、'.join(t['columns'])+'。'+('需要检查行序。' if t['kind']=='ordered' else '不限定行序。'))
                    queries.extend(['-- '+title+'　'+t['text'],t['sql']])
                guide.append('> 思路　'+t['hint'])
                answers.append(sqlblock(t['sql']))
                cols,rows=expected(k)
                if rows:
                    sample=' | '.join('NULL' if x is None else str(x) for x in rows[0])
                    answers.append(f'核对结果共 {len(rows)} 行。示例行如下。\n\n{fence}text\n{sample}\n{fence}')
                else:
                    answers.append('本题返回空集。请同时核对输出字段。')
            answers.append(t['note'] or t['hint'])
    for file,lines in [('自学手册.md',guide),('参考解析.md',answers),('sql/05_queries_full.sql',queries)]:
        (ROOT/file).write_text('\n\n'.join(lines)+'\n','utf8',newline='\n')
if __name__=='__main__':main()
