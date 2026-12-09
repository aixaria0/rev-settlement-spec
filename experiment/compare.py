"""One unchanged exchange client; two independently expressed synthetic stores.

The adapter presents purse methods and opaque payment handles. It does not
provide an actual object-capability security boundary or a network transport.
"""
from dataclasses import dataclass
from itertools import product
import hashlib
import json
from .materialized import Materialized
from .journal import Journal

@dataclass(frozen=True)
class Payment:
    session: object
    handle: int

class Adapter:
    def __init__(self, backend):
        self.backend = backend

    def reopen(self):
        self.backend = type(self.backend).restore(self.backend.snapshot())

    def purse(self, key):
        return Purse(self, key)

    def describe(self, payment):
        if payment.session is not self:
            return None
        return self.backend.describe(payment.handle)

@dataclass(frozen=True)
class Purse:
    adapter: Adapter
    key: int

    def balance(self):
        return self.adapter.backend.balance(self.key)

    def withdraw(self, amount):
        handle = self.adapter.backend.withdraw(self.key, amount)
        return None if handle is None else Payment(self.adapter, handle)

    def deposit(self, payment):
        return (payment.session is self.adapter and
                self.adapter.backend.deposit(self.key, payment.handle))

class Shop:
    def __init__(self, describe, stock, proceeds, price):
        self.describe = describe
        self.stock = stock
        self.proceeds = proceeds
        self.price = price

    def buy(self, offered):
        if self.describe(offered) != ("moola", self.price):
            return "Refused", offered
        if self.stock.balance() == 0:
            return "SoldOut", offered
        # Synchronous honest-shop experiment only. No cross-vat atomicity claim.
        widget = self.stock.withdraw(1)
        if widget is None or not self.proceeds.deposit(offered):
            raise AssertionError("inconsistent honest shop")
        return "Bought", widget

def purchase(wallet, closet, shop, price):
    offered = wallet.withdraw(price)
    if offered is None:
        return "InsufficientFunds"
    outcome, returned = shop.buy(offered)
    target = closet if outcome == "Bought" else wallet
    assert target.deposit(returned), "expected live returned payment"
    return outcome

def workload(backend, money, stock, price, attempts, reopen_each):
    m = Adapter(backend())
    wallet, proceeds, closet, inventory = [m.backend.purse(brand) for brand in
                                           ("moola","moola","widget","widget")]
    m.backend.mint_into(wallet,money)
    m.backend.mint_into(inventory,stock)
    def observe():
        return [m.purse(k).balance() for k in (wallet,closet,proceeds,inventory)]
    records=[]
    bought=0
    for _ in range(attempts):
        prior = observe()
        shop = Shop(m.describe,m.purse(inventory),m.purse(proceeds),price)
        outcome = purchase(m.purse(wallet),m.purse(closet),shop,price)
        expected = ("InsufficientFunds" if prior[0] < price else
                    "SoldOut" if prior[3] == 0 else "Bought")
        assert outcome == expected, (outcome,expected)
        bought += int(outcome == "Bought")
        expected_balances = [money-bought*price,bought,bought*price,stock-bought]
        assert observe() == expected_balances, (observe(),expected_balances)
        if reopen_each:
            m.reopen()
            assert observe() == expected_balances
        records.append({"outcome":outcome,"balances":observe()})
    before=observe()
    m.reopen()
    assert observe()==before
    return {"trace":records,"after_reopen":observe()}

def identity_checks(backend):
    m=Adapter(backend())
    source=m.backend.purse("moola")
    receiver=m.backend.purse("moola")
    wrong=m.backend.purse("widget")
    m.backend.mint_into(source,10)
    pay=m.purse(source).withdraw(3)
    assert pay is not None
    assert not m.purse(wrong).deposit(pay)
    assert m.describe(pay)==("moola",3)
    assert m.purse(source).balance()==7 and m.purse(wrong).balance()==0
    assert m.purse(receiver).deposit(pay)
    assert not m.purse(source).deposit(pay)
    m.reopen()
    assert m.describe(pay) is None
    assert not m.purse(receiver).deposit(pay)
    assert [m.purse(k).balance() for k in (source,receiver,wrong)]==[7,3,0]
    return {"wrong_brand_refused":True,"refusal_preserves_live":True,
            "second_deposit_refused":True,"spent_after_reopen":True}

def compare():
    # Ordered bounded grid, with and without rehydration after every purchase.
    cases=0
    observations=0
    digest=hashlib.sha256()
    for case in product(range(11),range(3),range(1,4),range(5),(False,True)):
        a=workload(Materialized,*case)
        b=workload(Journal,*case)
        if a!=b:
            raise AssertionError({"case":case,"materialized":a,"journal":b})
        cases+=1
        observations+=len(a["trace"])+1
        digest.update((json.dumps([case,a],sort_keys=True,separators=(",",":"))+"\n").encode())
    canonical=workload(Materialized,10,1,3,2,False)
    assert canonical==workload(Journal,10,1,3,2,False)
    assert canonical["after_reopen"]==[7,1,3,0]
    assert [x["outcome"] for x in canonical["trace"]]==["Bought","SoldOut"]
    identities={b.__name__:identity_checks(b) for b in (Materialized,Journal)}
    return {"scope":"synthetic differential workload; not actual Rholo/IC interop",
            "bounds":{"money":[0,10],"stock":[0,2],"price":[1,3],"attempts":[0,4],
                      "reopen_after_each":[False,True]},
            "matched_cases":cases,"matched_observation_points":observations,
            "trace_sha256":digest.hexdigest(),
            "oros_reference":canonical,"identity_checks":identities}

if __name__=="__main__":
    print(json.dumps(compare(),indent=2,sort_keys=True))
