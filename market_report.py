"""Aggregate private, same-period Shorts data. No network calls."""
import csv
from decimal import Decimal
from pathlib import Path
import sys


def report(rows):
    markets={}
    for row in rows:
        code=row["country"].strip().upper()
        if not code.isalpha() or len(code)!=2:
            raise ValueError("Expected a two-letter country code")
        engaged=int(row["engaged_views"])
        revenue=Decimal(row["revenue_usd"])
        if engaged<0 or not revenue.is_finite() or revenue<0:
            raise ValueError("Check engaged views and USD revenue")
        total=markets.setdefault(code,[0,Decimal(0)])
        total[0]+=engaged
        total[1]+=revenue
    return {code:(views,usd,(1000*usd/views).quantize(Decimal(".001")) if views else None)
            for code,(views,usd) in sorted(markets.items())}


if __name__=="__main__":
    with Path(sys.argv[1]).open(encoding="utf-8-sig",newline="") as f:
        print("country engaged_views revenue_usd rpm_usd")
        for code,(views,usd,rpm) in report(csv.DictReader(f)).items():
            print(code,views,usd,rpm if rpm is not None else "N/A")
