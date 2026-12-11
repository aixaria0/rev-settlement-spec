import concurrent.futures,tempfile,unittest,json
from pathlib import Path
from spike import Store,check,root

class RuntimeSpike(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"fixture.db"
        self.s=Store(self.path);self.seq=0
    def tearDown(self):self.s.close();self.tmp.cleanup()
    def do(self,*cmd,ok=True):
        self.seq+=1
        r=self.s.apply(str(self.seq),list(cmd))
        self.assertEqual(r["accepted"],ok,r);return r
    def funded(self):
        self.do("empty","a");self.do("empty","b")
        self.do("fund","a","f",10);self.do("credit","f")
    def test_fund_credit_and_redeem(self):
        self.funded()
        self.do("withdraw","a","t",3);self.do("deposit","b","t")
        self.do("reserve","b","r",2);self.do("pay","r")
        self.assertEqual(check(self.s.snapshot()),dict(R=8,E=92,S=8,F=0,P=0,margin=0))
        self.assertEqual(self.s.verify_history()[0],8)
    def test_pending_projection(self):
        self.do("empty","a");self.do("fund","a","f",10)
        self.assertEqual(check(self.s.snapshot())["F"],10)
        self.do("credit","f");self.do("reserve","a","r",7)
        self.assertEqual(check(self.s.snapshot())["P"],7)
        self.do("refuse","r");self.assertEqual(check(self.s.snapshot())["P"],7)
        self.do("restore","r");self.do("restore","r",ok=False)
        self.assertEqual(check(self.s.snapshot())["S"],10)
    def test_zero_payment_lifecycle(self):
        self.funded();self.do("withdraw","a","t",0);self.do("deposit","b","t")
        self.do("deposit","b","t",ok=False)
        self.assertEqual(self.s.snapshot()["payments"][0]["life"],"spent")
    def test_refusal_preserves_snapshot(self):
        self.funded();before=root(self.s.snapshot())
        self.do("withdraw","a","t",11,ok=False);self.assertEqual(root(self.s.snapshot()),before)
    def test_reopen_and_request_retry(self):
        self.funded();self.do("reserve","a","r",4)
        result=self.s.apply("paid",["pay","r"]);before=root(self.s.snapshot())
        self.s.close();self.s=Store(self.path)
        self.assertEqual(self.s.apply("paid",["pay","r"]),result)
        self.assertEqual(root(self.s.snapshot()),before);self.do("restore","r",ok=False)
        self.s.verify_history()
    def test_request_conflict(self):
        self.funded();before=root(self.s.snapshot())
        with self.assertRaises(ValueError):self.s.apply("3",["fund","a","other",1])
        self.assertEqual(root(self.s.snapshot()),before)
    def test_precommit_rollback(self):
        self.funded();before=root(self.s.snapshot())
        with self.assertRaises(RuntimeError):self.s.apply("pending",["reserve","a","r",4],rollback_fixture=True)
        self.s.close();self.s=Store(self.path)
        self.assertEqual(root(self.s.snapshot()),before)
        self.assertTrue(self.s.apply("pending",["reserve","a","r",4])["accepted"])
        self.s.verify_history()
    def test_competing_deposits(self):
        self.funded();self.do("empty","c");self.do("withdraw","a","t",3)
        def worker(p):
            s=Store(self.path)
            try:return s.apply("deposit-"+p,["deposit",p,"t"])
            finally:s.close()
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(worker,["b","c"]))
        self.assertEqual(sum(r["accepted"] for r in results),1)
        self.assertEqual(check(self.s.snapshot())["S"],10);self.s.verify_history()
    def test_independent_replay(self):
        self.funded();self.do("withdraw","a","t",3);self.do("deposit","b","t")
        other=Store(Path(self.tmp.name)/"independent.db")
        try:
            for req,cmd in self.s.db.execute("SELECT request,command FROM journal ORDER BY seq"):
                other.apply(req,json.loads(cmd))
            self.assertEqual(other.verify_history(),self.s.verify_history())
        finally:other.close()
if __name__=="__main__":unittest.main(verbosity=2)
