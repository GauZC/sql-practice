import unittest
from engine import execute, evaluate, expected, TASKS, LESSONS, catalog

class Lab(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual((20,200,7),(len(LESSONS),len(TASKS),len(catalog()['tables'])))
        self.assertIn('百分之几',TASKS['2-15']['text'])
        self.assertIn('前 20 行',TASKS['3-01']['text'])
        self.assertEqual(len([q for q in TASKS.values() if q['kind']=='quiz']),40)
        for i,l in enumerate(LESSONS,1):
            for j,q in enumerate(l['tasks'],1):
                self.assertEqual(q['id'],f'{i}-{j:02}')
                if q['kind']=='quiz':
                    self.assertEqual(len(q['options']),3)
                    self.assertIn(q['sql'],'ABC')
                self.assertTrue(q['hint'] and q['text'] and q['sql'])
            if i<=14 or i==20:
                execute(l['demo'])

    def test_seed(self):
        self.assertEqual(expected('20-01')[1],[(210,0,0)])
        self.assertEqual(expected('14-06')[1],[(146,13506.0,92.51,57)])
        self.assertEqual(expected('14-23')[1],[(60,10,16.67)])
        self.assertEqual(expected('14-24')[1],[(54,10,18.52)])
        self.assertEqual(expected('2-15')[1],[(92.51,2714.,20.09)])
        self.assertEqual(expected('2-14')[1],[('2026-10',44,3986.),('2026-11',102,9520.)])
        self.assertEqual(sum(r[2] for r in expected('20-05')[1]),10)
        self.assertEqual(sum(r[1] for r in expected('20-03')[1]),57)
        self.assertEqual(sum(r[2] for r in expected('20-06')[1]),sum(r[1]-r[3] for r in expected('20-06')[1]))

    def test_answers(self):
        for q in TASKS.values():
            with self.subTest(qid=q['id']):
                self.assertTrue(evaluate(q['id'],q['sql'],True)['ok'])
                self.assertFalse(evaluate(q['id'],'X' if q['kind']=='quiz' else "SELECT 987654",True)['ok'])

    def test_grading(self):
        def submit(k,s):return evaluate(k,s,True)['ok']
        self.assertTrue(submit('1-01','select * from users order by user_id asc limit 0,10'))
        self.assertFalse(submit('1-01','select * from users limit 10'))
        self.assertFalse(submit('1-01','select * from users order by user_id desc limit 10'))
        self.assertFalse(submit('1-17','select 60'))
        self.assertFalse(submit('1-04','select 6'))
        self.assertTrue(submit('1-17','select count(user_id) as n from users'))
        self.assertFalse(submit('3-06','select user_id,user_name,city,register_date from users where 0'))
        self.assertTrue(submit('1-11','select order_id,product,amount from orders where status=\'已取消\' order by amount desc,order_id desc'))
        self.assertTrue(submit('12-03','UPDATE stock SET qty=15 WHERE sku=3;'))
        self.assertFalse(submit('12-03','UPDATE stock SET qty=15;'))
        self.assertFalse(submit('13-04','CREATE INDEX idx_buyer_date ON orders(create_date,user_id)'))
        self.assertFalse(submit('13-05','CREATE TABLE paid_orders AS SELECT order_id,user_id,amount FROM orders'))
        self.assertFalse(submit('15-01','A'))

    def test_isolation(self):
        self.assertEqual(execute('DELETE FROM stock; SELECT COUNT(*) FROM stock')[1],[(0,)])
        self.assertEqual(execute('SELECT COUNT(*) FROM stock;')[1],[(4,)])
        self.assertEqual(execute("SELECT '日期；/10，'，3/2；")[1],[('日期；/10，',1.5)])
        self.assertFalse(evaluate('1-01','SELECT bad_name FROM users',False)['ok'])
        self.assertFalse(evaluate('1-01','SELECT * FROM orders a,orders b',False)['ok'])

if __name__=='__main__':unittest.main()
