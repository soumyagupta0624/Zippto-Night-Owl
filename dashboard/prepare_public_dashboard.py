"""Create public dashboard summaries locally from the private validated Parquet.

Run from the repository with:
    python dashboard/prepare_public_dashboard.py

No network calls. The private Parquet is never copied to the public output.
"""
from itertools import combinations
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "dashboard"
PRIVATE = DATA / "dashboard_orders.parquet"

MONEY = [
    "gmv", "net_gmv", "refund_amount", "net_revenue",
    "rider_cost_per_order", "packaging_cost", "night_store_cost",
    "contribution_margin",
]
DIMS = ["city", "week", "hour_band", "order_hour", "experiment_group"]


def subsets(values):
    for k in range(1, len(values) + 1):
        yield from combinations(values, k)


def key(values):
    return "|".join(sorted(map(str, values)))


def aggregate(frame, dims):
    # Financial columns and on_time contain totals, not per-order averages.
    return (frame.groupby(dims, observed=True)
            .agg(orders=("gmv", "size"), on_time=("on_time", "sum"),
                 **{m: (m, "sum") for m in MONEY})
            .reset_index())


def build(source=PRIVATE, dest=DATA):
    d = pd.read_parquet(source)
    for col in ["city", "hour_band", "experiment_group", "store_id"]:
        d[col] = d[col].astype(str)
    n = d[d.hour_band.eq("Night")].copy()
    assert len(d) == 173726 and len(n) == 29343
    assert np.isclose(d.contribution_margin.sum(), 13398800.33, atol=.01, rtol=0)
    assert np.isclose(n.night_store_cost.sum(), 2060800, atol=.01, rtol=0)

    facts = aggregate(d, DIMS)
    stores = aggregate(n, ["city", "store_id", "week", "experiment_group"])
    # Avoid publishing monetary values for sparse cells. Stop rather than silently
    # altering totals if the data differs from the supplied hackathon dataset.
    for name, frame in [("hourly", facts), ("stores", stores)]:
        if frame.orders.min() < 10:
            raise ValueError(f"{name} has a cell with fewer than 10 orders. Do not publish.")
    assert facts.orders.sum() == len(d)
    assert stores.orders.sum() == len(n)
    for m in MONEY:
        assert np.isclose(facts[m].sum(), d[m].sum(), atol=.01, rtol=0), m
        assert np.isclose(stores[m].sum(), n[m].sum(), atol=.01, rtol=0), m
    assert facts.on_time.sum() == d.on_time.sum()
    assert stores.on_time.sum() == n.on_time.sum()

    # Customer IDs are used transiently, on your computer only. Public file
    # stores counts for every selectable city subset, experiment subset and
    # contiguous week window; unique counts and repeat rates are NOT additive.
    compact = (n.groupby(["city", "week", "experiment_group", "customer_id"],
                         observed=True).size().rename("orders").reset_index())
    cities = sorted(d.city.unique())
    groups = sorted(d.experiment_group.unique())
    weeks = sorted(map(int, d.week.unique()))
    records = []
    for city_set in subsets(cities):
        city_rows = compact[compact.city.isin(city_set)]
        for group_set in subsets(groups):
            cg = city_rows[city_rows.experiment_group.isin(group_set)]
            for a in weeks:
                for b in weeks:
                    if b < a:
                        continue
                    counts = (cg[cg.week.between(a, b)]
                              .groupby("customer_id").orders.sum())
                    records.append({
                        "cities": key(city_set), "groups": key(group_set),
                        "week_start": a, "week_end": b,
                        "active": len(counts), "repeat": int(counts.ge(2).sum()),
                        "one_time": int(counts.eq(1).sum()),
                        "repeat_2_3": int(counts.between(2, 3).sum()),
                        "frequent_4_5": int(counts.between(4, 5).sum()),
                        "power_6_plus": int(counts.ge(6).sum()),
                        "night_orders": int(counts.sum()),
                    })
    stats = pd.DataFrame(records)
    all_stats = stats[
        stats.cities.eq(key(cities)) & stats.groups.eq(key(groups))
        & stats.week_start.eq(min(weeks)) & stats.week_end.eq(max(weeks))
    ].iloc[0]
    assert all_stats.active == n.customer_id.nunique() == 8968
    assert all_stats["repeat"] == 7687
    assert all_stats.night_orders == len(n)
    assert (stats.active == stats[["one_time", "repeat_2_3", "frequent_4_5", "power_6_plus"]].sum(axis=1)).all()
    assert (stats["repeat"] == stats.active - stats.one_time).all()

    dest.mkdir(parents=True, exist_ok=True)
    for name, frame in [
        ("public_hourly.parquet", facts),
        ("public_stores.parquet", stores),
        ("public_customer_stats.parquet", stats),
    ]:
        assert "customer_id" not in frame.columns and "order_id" not in frame.columns
        frame.to_parquet(dest / name, index=False)
        print(f"{name}: {len(frame):,} aggregate rows")
    print("All summary reconciliation checks passed.")
    print("Orders:", facts.orders.sum(), "| Night orders:", stores.orders.sum())
    print(f"Night contribution: INR {stores.contribution_margin.sum():,.2f}")
    print(f"Night repeat rate: {all_stats['repeat'] / all_stats.active * 100:.2f}%")
    print(f"Smallest hourly cell: {facts.orders.min()}; smallest store cell: {stores.orders.min()}")
    print("Private order-level Parquet was not exported or modified.")
    return facts, stores, stats


if __name__ == "__main__":
    build()
