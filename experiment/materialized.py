"""Materialized purse/payment records. Synthetic reference backend."""
import json

class Materialized:
    def __init__(self):
        self.purses = {}
        self.payments = {}
        self.next_id = 0

    def purse(self, brand):
        key = self.next_id
        self.next_id += 1
        self.purses[key] = [brand, 0]
        return key

    def mint_into(self, purse, amount):
        assert type(amount) is int and amount >= 0
        self.purses[purse][1] += amount

    def balance(self, purse):
        return self.purses[purse][1]

    def withdraw(self, purse, amount):
        brand, held = self.purses[purse]
        if type(amount) is not int or not 0 < amount <= held:
            return None
        key = self.next_id
        self.next_id += 1
        self.purses[purse][1] -= amount
        self.payments[key] = [brand, amount, True]
        return key

    def describe(self, payment):
        item = self.payments.get(payment)
        return tuple(item[:2]) if item and item[2] else None

    def deposit(self, purse, payment):
        item = self.payments.get(payment)
        if item is None or not item[2] or item[0] != self.purses[purse][0]:
            return False
        self.purses[purse][1] += item[1]
        item[2] = False
        return True

    def snapshot(self):
        return json.dumps([self.next_id, self.purses, self.payments], sort_keys=True)

    @classmethod
    def restore(cls, snapshot):
        obj = cls()
        obj.next_id, purses, payments = json.loads(snapshot)
        obj.purses = {int(k): v for k,v in purses.items()}
        obj.payments = {int(k): v for k,v in payments.items()}
        return obj
