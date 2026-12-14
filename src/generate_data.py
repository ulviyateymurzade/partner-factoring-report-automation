"""Sintetik partnyor faktorinqi (hissə-hissə ödəniş) məlumatı. Real məlumat deyil."""
from pathlib import Path
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
AS_OF = pd.Timestamp("2026-11-30")


def main():
    DATA.mkdir(exist_ok=True)
    rng = np.random.default_rng(7)
    partners = pd.DataFrame({
        "partner_id": range(1, 13),
        "partner_name": [f"Partnyor {i:02d}" for i in range(1, 13)],
        "category": rng.choice(["Elektronika", "Mebel", "Tibb", "Təhsil"], 12),
    })
    contracts, schedule = [], []
    for cid in range(1, 1501):
        start = pd.Timestamp("2025-06-01") + pd.Timedelta(days=int(rng.integers(0, 540)))
        months = int(rng.choice([3, 6, 12]))
        amount = round(float(rng.lognormal(6.5, 0.6)), 2)
        partner = int(rng.integers(1, 13))
        contracts.append((cid, int(rng.integers(1, 901)), partner, start, months, amount))
        risk = 0.14 if partner in (3, 9) else 0.05   # iki partnyor daha riskli
        part = round(amount / months, 2)
        for k in range(1, months + 1):
            due = start + pd.DateOffset(months=k)
            value = part if k < months else round(amount - part * (months - 1), 2)
            paid = None
            if due <= AS_OF and rng.random() > risk:
                paid = min(due + pd.Timedelta(days=int(rng.integers(-3, 6))), AS_OF)
            schedule.append((cid, k, due, value, paid))

    partners.to_csv(DATA / "partners.csv", index=False)
    pd.DataFrame(contracts, columns=["contract_id", "customer_id", "partner_id", "start_date",
                                     "months", "amount"]).to_csv(DATA / "contracts.csv", index=False)
    pd.DataFrame(schedule, columns=["contract_id", "installment_no", "due_date", "amount",
                                    "paid_date"]).to_csv(DATA / "schedule.csv", index=False)


if __name__ == "__main__":
    main()
