"""Synthetic closed-domain persistence experiment; not Rholo or a payment service."""
import hashlib,json,sqlite3,importlib.util
from copy import deepcopy
from pathlib import Path
spec=importlib.util.spec_from_file_location("projection",Path(__file__).resolve().parent.parent/"rev-representation"/"check_snapshot.py")
projection=importlib.util.module_from_spec(spec)
spec.loader.exec_module(projection)

def encode(obj): return json.dumps(obj,sort_keys=True,separators=(",",":"))
def root(obj): return hashlib.sha256(encode(obj).encode()).hexdigest()
def initial():
    return dict(domain="synthetic",reserve=0,external=100,genesis_total=100,purses=[],payments=[],obligations=[])
def check(x):
    r=projection.validate(x)
    if r["errors"] or r["projection"]["margin"]!=0: raise ValueError("invalid projection")
    return r["projection"]
def lookup(items,id):
    for item in items:
        if item["id"]==id:return item
    raise ValueError("unknown identity")
def add(x,kind,id,amount,**extra):
    if not isinstance(id,str) or not id or any(r["id"]==id for k in ("purses","payments","obligations") for r in x[k]):
        raise ValueError("identity not fresh")
    x[kind].append(dict(id=id,amount=amount,domain=x["domain"],**extra))
def amount(n):
    if type(n) is not int or not 0<=n<=projection.MAX:raise ValueError("amount")
    return n
def effect(x,cmd):
    """Trusted synthetic fixtures only; no real authority mechanism."""
    y=deepcopy(x); op,*args=cmd
    if op=="empty":
        p,=args;add(y,"purses",p,0)
    elif op=="fund":
        p,ob,n=args;n=amount(n);lookup(y["purses"],p)
        if y["external"]<n:raise ValueError("insufficient external balance")
        add(y,"obligations",ob,n,phase="funded_uncredited",purse=p)
        y["external"]-=n;y["reserve"]+=n
    elif op=="credit":
        ob,=args;o=lookup(y["obligations"],ob)
        if o["phase"]!="funded_uncredited":raise ValueError("wrong phase")
        lookup(y["purses"],o["purse"])["amount"]+=o["amount"];o["phase"]="terminal"
    elif op=="withdraw":
        p,t,n=args;n=amount(n);purse=lookup(y["purses"],p)
        if purse["amount"]<n:raise ValueError("insufficient purse")
        add(y,"payments",t,n,life="live");purse["amount"]-=n
    elif op=="deposit":
        p,t=args;purse=lookup(y["purses"],p);pay=lookup(y["payments"],t)
        if pay["life"]!="live":raise ValueError("spent payment")
        purse["amount"]+=pay["amount"];pay.update(amount=0,life="spent")
    elif op=="reserve":
        p,ob,n=args;n=amount(n);purse=lookup(y["purses"],p)
        if purse["amount"]<n:raise ValueError("insufficient purse")
        add(y,"obligations",ob,n,phase="reserved_unpaid",purse=p);purse["amount"]-=n
    elif op in ("pay","refuse","restore"):
        ob,=args;o=lookup(y["obligations"],ob);n=o["amount"]
        if op=="pay":
            if o["phase"]!="reserved_unpaid" or y["reserve"]<n:raise ValueError("cannot pay")
            y["reserve"]-=n;y["external"]+=n;o["phase"]="terminal"
        elif op=="refuse":
            if o["phase"]!="reserved_unpaid":raise ValueError("cannot refuse")
            o["phase"]="refused_unrestored"
        else:
            if o["phase"]!="refused_unrestored":raise ValueError("cannot restore")
            lookup(y["purses"],o["purse"])["amount"]+=n;o["phase"]="terminal"
    else:raise ValueError("unsupported fixture action")
    check(y);return y

class Store:
    def __init__(self,path):
        self.db=sqlite3.connect(path,timeout=10,isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute("CREATE TABLE IF NOT EXISTS snapshot (id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS journal (seq INTEGER PRIMARY KEY, request TEXT UNIQUE NOT NULL, command TEXT NOT NULL, result TEXT NOT NULL, digest TEXT NOT NULL)")
        self.db.execute("INSERT OR IGNORE INTO snapshot VALUES (1,?)",(encode(initial()),))
    def close(self):self.db.close()
    def snapshot(self):return json.loads(self.db.execute("SELECT body FROM snapshot WHERE id=1").fetchone()[0])
    def apply(self,request,cmd,rollback_fixture=False):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            row=self.db.execute("SELECT command,result FROM journal WHERE request=?",(request,)).fetchone()
            if row:
                if row[0]!=encode(cmd):raise ValueError("request conflict")
                self.db.execute("COMMIT");return json.loads(row[1])
            x=self.snapshot()
            try:y=effect(x,cmd);result={"accepted":True}
            except ValueError as exc:y=x;result={"accepted":False,"reason":str(exc)}
            self.db.execute("UPDATE snapshot SET body=? WHERE id=1",(encode(y),))
            self.db.execute("INSERT INTO journal(request,command,result,digest) VALUES (?,?,?,?)",(request,encode(cmd),encode(result),root(y)))
            if rollback_fixture:raise RuntimeError("synthetic precommit rollback")
            self.db.execute("COMMIT");return result
        except BaseException:
            if self.db.in_transaction:self.db.execute("ROLLBACK")
            raise
    def verify_history(self):
        x=initial()
        rows=self.db.execute("SELECT command,result,digest FROM journal ORDER BY seq").fetchall()
        for cmd,recorded,digest in rows:
            try:y=effect(x,json.loads(cmd));result={"accepted":True}
            except ValueError as exc:y=x;result={"accepted":False,"reason":str(exc)}
            assert encode(result)==recorded and root(y)==digest
            x=y
        assert x==self.snapshot()
        return len(rows),root(x)
