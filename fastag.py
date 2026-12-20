"""FASTag penalty interface.

IMPORTANT: automatic deduction of fines needs legal authorisation (Motor Vehicles Act e-challan
framework) and an authorised integration with the FASTag / NETC ecosystem. This prototype uses
a MOCK client that only writes a challan ledger. Replace MockFastagClient with the authorised
client in Phase 3, after approval.
"""
import csv
import os
import time


class MockFastagClient:
    def __init__(self, ledger="data/challan_ledger.csv"):
        self.ledger = ledger
        os.makedirs(os.path.dirname(ledger), exist_ok=True)

    def penalise(self, plate, reason="red-light violation at SafeCross crosswalk", amount=None):
        row = [time.strftime("%Y-%m-%d %H:%M:%S"), plate, reason, amount if amount is not None else "per-notified-rate", "LOGGED (mock)"]
        new = not os.path.exists(self.ledger)
        with open(self.ledger, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["time", "plate", "reason", "amount", "status"])
            w.writerow(row)
        return {"plate": plate, "status": "LOGGED (mock)"}
