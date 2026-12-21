"""离线读码课程。每课两个案例，每个案例两道题。按课程顺序给备份分配稳定编号。"""
from pathlib import Path
from functools import lru_cache
import re

DIR = Path(__file__).parent / 'reading'
LANGS = ('core', 'py', 'cpp', 'java', 'c')


def lesson(source, lang, number):
    title, topic, ask, guide = source[0][2:].split('|')
    cases = []
    for row in source[1:]:
        if row.startswith('## '):
            name, goal = row[3:].split('|')
            cases.append(dict(title=name, goal=goal, lines=[], tasks=[]))
        elif row.startswith('? '):
            text, answer, b, c, note = row[2:].split('|')
            case = cases[-1]
            letter = chr(96 + len(cases))
            key = f'{lang}{number}{letter}{len(case["tasks"])+1}'
            # 固定题号和题干对应的选项顺序，复习时仍能核对答案。
            index = sum(ord(x) * (i+1) for i,x in enumerate(key + text)) % 3
            options = [b, c]
            options.insert(index, answer)
            case['tasks'].append(dict(id=key, text=text, options=options, answer=index, note=note))
        else:
            code, meaning = row.split(' ~ ')
            cases[-1]['lines'].append([code, meaning])
    if len(cases)!=2 or any(len(c['tasks'])!=2 or not c['lines'] for c in cases):
        raise ValueError(f'{lang} 第 {number} 课内容不完整')
    return dict(no=number, title=title, topic=topic, ask=ask, guide=guide, cases=cases)


@lru_cache(maxsize=1)
def library():
    books = {}
    for lang in LANGS:
        source = (DIR/(lang+'.txt')).read_text('utf8').strip()
        groups = re.split(r'\n\s*(?=# )',source)
        books[lang] = [lesson([s for s in g.splitlines() if s.strip()],lang,n)
                       for n,g in enumerate(groups,1)]
    terms = []
    for row in (DIR/'terms.txt').read_text('utf8').splitlines():
        if row.startswith('# '):
            category = row[2:]
        elif row.strip():
            word, meaning, target = row.split('|')
            key = target + ('a' if target[-1].isdigit() else '') + '1'
            terms.append(dict(word=word, meaning=meaning, target=key, category=category))
    return dict(books=books, terms=terms, projects=project_library())


def project_library():
    """目录中每个文件都用局部短名引用，避免改路径时漏改练习答案。"""
    index = []
    for row in (DIR/'files.txt').read_text('utf8').splitlines():
        if row.strip():
            kind, aliases, role, tip = row.split('|')
            index.append(dict(kind=kind, aliases=aliases.split(','), role=role, tip=tip))

    projects = []
    for row in (DIR/'projects.txt').read_text('utf8').splitlines():
        if not row.strip():
            continue
        if row.startswith('# '):
            slug, title, root, stack, b, c, proof = row[2:].split('|')
            no = len(projects)+1
            options = [b,c]
            answer = (sum(map(ord,slug))+no) % 3
            options.insert(answer,stack)
            files = {}
            tasks = []
            p = dict(slug=slug, title=title, root=root, no=no, stack=stack, proof=proof,
                     files=files, tasks=tasks)
            projects.append(p)
            tasks.append(dict(title=title+' · 判断技术栈', label='辨认技术栈',
                              text='根据依赖、入口和业务文件，这个项目最可能采用哪套技术？',
                              options=options, answer=answer, note=proof))
        elif row.startswith('> '):
            path, note = row[2:].split('|')
            p.update(flow=path.split(), chain=note)
        elif row.startswith('? '):
            name, text, selection, note = row[2:].split('|')
            tasks.append(dict(title=title+' · '+name, label=name, text=text,
                              targets=selection.split(), note=note))
        else:
            address, role, excerpt, purpose = row.split('|')
            key, path = address.split(' ',1)
            if key in files:
                raise ValueError('重复的文件编号 '+slug+'/'+key)
            files[key]=dict(path=path, role=role, excerpt=excerpt, purpose=purpose)
    for p in projects:
        for n,task in enumerate(p['tasks'],1):
            task.update(id=f"work-{p['slug']}-{n}",lesson=p['no'],number=n)
            for key in task.get('targets',[])+p['flow']:
                if key not in p['files']:
                    raise ValueError('未知文件 '+p['slug']+'/'+key)
    ecosystems=[]
    for row in (DIR/'ecosystems.txt').read_text('utf8').splitlines():
        if not row.strip():
            continue
        name, examples, features, entry, change = row.split('|')
        ecosystems.append(dict(name=name,examples=examples.split(),features=features,
                               entry=entry,change=change))
    return dict(units=projects, reference=index, ecosystems=ecosystems)
