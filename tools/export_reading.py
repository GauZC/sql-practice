"""将与阅读界面相同的离线内容导出成可单独翻阅的讲义。"""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from reading import library

def export():
    data=library()
    lines=['# 读懂 AI 代码', '', '每例先看需求，再读片段。尝试自己回答两问，最后核对逐行说明与解析。示例可能省略依赖、周边函数和启动步骤，部分故意包含错误，适合阅读和讨论。', '']
    labels={'core':'计算机通识','py':'Python','cpp':'C++','java':'Java','c':'C 语言'}
    for lang,lessons in data['books'].items():
        lines += ['## '+labels[lang],'']
        for lesson in lessons:
            lines += [f"### {lesson['no']:02d} {lesson['title']}",'',lesson['ask'],'',lesson['guide'],'']
            for case in lesson['cases']:
                fence='python' if lang=='py' else 'text' if lang=='core' else lang
                lines += ['#### '+case['title'],'',case['goal'],'','```'+fence,*[s for s,_ in case['lines']],'```','']
                for i,t in enumerate(case['tasks']):
                    lines += [f"**第 {i+1} 问**　{t['text']}",'']
                    lines += [f"- {letter}　{option}" for letter,option in zip('ABC',t['options'])]+['']
                lines += ['**逐行说明**','']+[f'{n}. {tip}' for n,(_,tip) in enumerate(case['lines'],1)]+['']
                for i,t in enumerate(case['tasks']):
                    lines += [f"第 {i+1} 问选 {'ABC'[t['answer']]}。{t['note']}",'']
    lines += ['## 术语速查','']
    cat=None
    for term in data['terms']:
        if term['category']!=cat:
            cat=term['category']
            lines += ['### '+cat,'']
        lines += ['**'+term['word']+'**　'+term['meaning'],'']
    (ROOT/'读懂AI代码.md').write_text('\n'.join(lines),'utf8')

if __name__=='__main__':export()
