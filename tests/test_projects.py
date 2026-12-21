"""维护主课的工程目录、文件引用、题号和索引必须自洽。"""
import unittest
from pathlib import PurePosixPath
from engine import catalog, TASKS
from reading import project_library


class Projects(unittest.TestCase):
    def test_inventory(self):
        course = catalog()['reading']
        self.assertEqual(course['projects'],project_library())
        units = course['projects']['units']
        self.assertEqual(len(units),14)
        self.assertEqual(len({u['slug'] for u in units}),14)
        self.assertEqual(sum(len(u['files']) for u in units),177)
        ids = {t['id'] for u in units for t in u['tasks']}
        self.assertEqual(len(ids),84)
        previous = {t['id'] for book in course['books'].values()
                    for lesson in book for case in lesson['cases'] for t in case['tasks']}
        self.assertEqual(len(ids | previous | set(TASKS)),500)
        self.assertIn('work-shop-1',ids)

    def test_paths_and_answers(self):
        for i,u in enumerate(project_library()['units'],1):
            with self.subTest(name=u['title']):
                self.assertEqual(i,u['no'])
                self.assertEqual(len(u['tasks']),6)
                files=u['files']
                self.assertEqual(len({f['path'] for f in files.values()}),len(files))
                self.assertTrue(u['chain'] and len(u['flow'])>=3)
                self.assertLessEqual(set(u['flow']),files.keys())
                for f in files.values():
                    p=PurePosixPath(f['path'])
                    self.assertFalse(p.is_absolute() or '..' in p.parts)
                    self.assertTrue(all(f.values()))
                for j,t in enumerate(u['tasks'],1):
                    self.assertEqual(t['id'],f"work-{u['slug']}-{j}")
                    self.assertTrue(t['note'] and t['text'] and t['label'])
                    if j==1:
                        self.assertEqual(t['options'][t['answer']],u['stack'])
                        self.assertEqual(len(set(t['options'])),3)
                    else:
                        self.assertTrue(t['targets'])
                        self.assertLessEqual(set(t['targets']),files.keys())
                        self.assertEqual(len(set(t['targets'])),len(t['targets']))

    def test_ecosystems(self):
        parts=project_library()
        self.assertEqual(len(parts['ecosystems']),10)
        self.assertEqual({slug for e in parts['ecosystems'] for slug in e['examples']},
                         {u['slug'] for u in parts['units']})

    def test_reference(self):
        ref=project_library()['reference']
        names=[(r['kind'],a.lower()) for r in ref for a in r['aliases']]
        self.assertEqual(len(names),234)
        self.assertEqual(len(names),len(set(names)))
        for key in [('文件','pom.xml'),('目录','src'),('后缀','.cpp'),('后缀','.tsx')]:
            self.assertIn(key,names)
        self.assertEqual({r['kind'] for r in ref},{'文件','目录','后缀'})

if __name__=='__main__':
    unittest.main()
