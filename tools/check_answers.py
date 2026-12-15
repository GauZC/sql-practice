"""运行离线回归。--mysql 可另外用已初始化的 MySQL 库核验只读题。"""
import subprocess,sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import TASKS, evaluate, expected, catalog
from course import LESSONS

def main():
    catalog()
    tests=0
    for lesson in LESSONS:
        for q in lesson['tasks']:
            result=evaluate(q['id'],q['sql'],True)
            if not result['ok']:raise ValueError((q['id'],result['message']))
            tests+=1
        print(f"{lesson['no']:02} {lesson['title']}  {len(lesson['tasks'])} 题通过")
    print(f'共 {tests} 题通过，包含离线 SQL、写入与结构检查、选择题。')
    if '--mysql' in sys.argv:
        from sqlrepl import find_mysql
        path=find_mysql()
        if not path:sys.exit('未找到 MySQL 客户端。')
        cmd=[path,'-h','127.0.0.1','-P',os.getenv('PRACTICE_PORT','3306'),'-u',os.getenv('PRACTICE_USER','root'),
             '-p','-D','mysql_study_lab','--batch','--default-character-set=utf8mb4']
        with open(Path(__file__).resolve().parents[1]/'sql/05_queries_full.sql','rb') as f:
            subprocess.run(cmd,stdin=f,stdout=subprocess.DEVNULL,check=True)
        print('原生 MySQL 只读参考查询均可执行。')
if __name__=='__main__':main()
