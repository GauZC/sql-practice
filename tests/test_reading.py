from collections import Counter
import ast
import unittest
from reading import library
from engine import TASKS, catalog


class Reading(unittest.TestCase):
    def test_course_and_links(self):
        data = catalog()['reading']
        self.assertEqual([18,9,9,9,9], [len(b) for b in data['books'].values()])
        tasks = {t['id']:t for b in data['books'].values() for u in b for c in u['cases'] for t in c['tasks']}
        self.assertEqual(len(tasks),216)
        self.assertFalse(set(tasks).intersection(TASKS))
        self.assertEqual(len({t['word'] for t in data['terms']}),160)
        for term in data['terms']:
            self.assertIn(term['target'], tasks)
        self.assertEqual(len({term['category'] for term in data['terms']}),7)
        counts = Counter(x['answer'] for x in tasks.values())
        self.assertTrue(all(counts[k] > 35 for k in range(3)),counts)

    def test_questions(self):
        for k,book in library()['books'].items():
            for u in book:
                self.assertTrue(u['ask'] and u['guide'])
                for c in u['cases']:
                    with self.subTest(lang=k,case=c['title']):
                        self.assertTrue(2 <= len(c['lines']) < 16)
                        self.assertTrue(all(a.strip() and b.strip() for a,b in c['lines']))
                        for t in c['tasks']:
                            self.assertIn(t['answer'],range(3))
                            self.assertEqual(len(set(t['options'])),3)
                            self.assertTrue(all(t['options']) and t['text'] and t['note'])
                        if k=='py':
                            ast.parse('\n'.join(a for a,b in c['lines']))

if __name__=='__main__': unittest.main()
