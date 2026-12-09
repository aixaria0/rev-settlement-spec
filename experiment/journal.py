"""Event-derived purse/payment state. No materialized backend imports."""
import json

class Journal:
    def __init__(self):
        self.events = []

    def view(self):
        accounts, notes, spent = {}, {}, set()
        for event in self.events:
            kind, *args = event
            if kind == "open":
                key, brand = args
                accounts[key] = [brand, 0]
            elif kind == "issue":
                key, amount = args
                accounts[key][1] += amount
            elif kind == "split":
                key, note, amount = args
                brand = accounts[key][0]
                accounts[key][1] -= amount
                notes[note] = (brand, amount)
            elif kind == "merge":
                key, note = args
                accounts[key][1] += notes[note][1]
                spent.add(note)
            else:
                raise ValueError("unrecognized event")
        return accounts, notes, spent

    def purse(self, brand):
        key = len(self.events)
        self.events.append(["open", key, brand])
        return key

    def mint_into(self, purse, amount):
        if type(amount) is not int or amount < 0:
            raise ValueError("invalid amount")
        if purse not in self.view()[0]:
            raise ValueError("unknown purse")
        self.events.append(["issue", purse, amount])

    def balance(self, purse):
        return self.view()[0][purse][1]

    def withdraw(self, purse, amount):
        if type(amount) is not int or amount <= 0 or self.balance(purse) < amount:
            return None
        note = len(self.events)
        self.events.append(["split", purse, note, amount])
        return note

    def describe(self, payment):
        _, notes, spent = self.view()
        return None if payment in spent else notes.get(payment)

    def deposit(self, purse, payment):
        accounts, notes, spent = self.view()
        if payment in spent or payment not in notes:
            return False
        if accounts[purse][0] != notes[payment][0]:
            return False
        self.events.append(["merge", purse, payment])
        return True

    def snapshot(self):
        return json.dumps(self.events, separators=(",", ":"))

    @classmethod
    def restore(cls, snapshot):
        obj = cls()
        obj.events = json.loads(snapshot)
        return obj
