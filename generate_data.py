import numpy as np, pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)

centres = pd.DataFrame([
    ("DE-1", "Germany",     260, 48, 1.00, 0.06),
    ("PL-1", "Poland",      200, 24, 0.95, 0.06),
    ("FR-1", "France",      220, 44, 1.45, 0.07),
    ("IT-1", "Italy",       180, 38, 1.10, 0.07),
    ("ES-1", "Spain",       160, 34, 1.00, 0.13),
    ("NL-1", "Netherlands",  90, 52, 0.90, 0.05),
], columns=["centre_id", "country", "weekly_capacity", "labour_rate_eur_h", "paint_queue_factor", "base_rework_rate"])
centres["parts_lead_factor"] = [1.0, 1.1, 1.0, 1.6, 1.1, 0.9]

segments = pd.DataFrame([
    ("small",   0.22,  9000, 0.13),
    ("compact", 0.34, 14000, 0.12),
    ("midsize", 0.22, 19000, 0.12),
    ("suv",     0.16, 25000, 0.11),
    ("premium", 0.06, 34000, 0.10),
], columns=["segment", "share", "avg_purchase_eur", "target_margin"])

WEEKS = 26
start = pd.Timestamp("2026-01-05")
cars, events = [], []
cid = 0
for _, c in centres.iterrows():
    for w in range(WEEKS):
        n = rng.poisson(c.weekly_capacity * rng.uniform(0.88, 0.98))
        for _ in range(n):
            cid += 1
            seg = segments.sample(1, weights="share", random_state=rng.integers(1e9)).iloc[0]
            purchase = round(seg.avg_purchase_eur * rng.lognormal(0, 0.18), -1)
            age = int(np.clip(rng.normal(5, 2.2), 1, 12))
            mileage = int(np.clip(rng.normal(age * 15000, 12000), 5000, 250000))
            damage = float(np.clip(rng.gamma(2.2, 1.3) + 0.15 * age, 0, 10))
            arrival = start + pd.Timedelta(days=int(w * 7 + rng.integers(0, 5)), hours=int(rng.integers(7, 16)))
            late_found = rng.random() < 0.06 + 0.018 * damage
            t = arrival
            car_events = []

            def stage(name, wait_days, hours, parts=0.0, attempt=1):
                global t
                s = t + pd.Timedelta(days=float(wait_days))
                e = s + pd.Timedelta(hours=float(hours) * 1.6)
                car_events.append((cid, name, attempt, s, e, round(hours, 2), round(parts, 2)))
                t = e

            stage("inspection", rng.uniform(0.3, 1.5), rng.uniform(1.4, 2.4))
            parts_needed = rng.random() < 0.55 + 0.04 * damage
            if parts_needed:
                stage("parts_wait", rng.gamma(2, (1.0 + 0.25 * damage) * c.parts_lead_factor / 2), 0,
                      parts=rng.gamma(2, 120 + 45 * damage))
            stage("mechanical", rng.uniform(0.2, 1.2), rng.gamma(2, (1.2 + 0.5 * damage) / 2))
            if late_found:
                stage("parts_wait", rng.gamma(2, 2.3 * c.parts_lead_factor), 0, parts=rng.gamma(2, 140), attempt=2)
                stage("mechanical", rng.uniform(0.2, 1.0), rng.gamma(2, 1.2), attempt=2)
            if rng.random() < 0.35 + 0.06 * damage:
                stage("bodywork_paint", rng.gamma(2, 0.9 * c.paint_queue_factor), rng.gamma(2, (2.5 + 0.8 * damage) / 2),
                      parts=rng.gamma(2, 60))
            stage("cleaning_photos", rng.uniform(0.2, 0.8), rng.uniform(1.5, 2.5))
            stage("quality_control", rng.uniform(0.1, 0.6), rng.uniform(0.6, 1.2))
            if rng.random() < c.base_rework_rate + (0.20 if late_found else 0):
                stage("rework", rng.uniform(0.3, 1.2), rng.gamma(2, 1.3))
                stage("quality_control", rng.uniform(0.1, 0.5), rng.uniform(0.5, 0.9), attempt=2)

            list_price = round(purchase * (1 + seg.target_margin) + 900 + 60 * damage, -1)
            cars.append((cid, c.centre_id, seg.segment, age, mileage, round(damage, 2), late_found,
                         arrival, t, purchase, list_price))
            events.extend(car_events)

cars = pd.DataFrame(cars, columns=["car_id", "centre_id", "segment", "age_years", "mileage_km", "damage_score",
                                   "late_found_damage", "arrived_at", "ready_at", "purchase_price_eur", "list_price_eur"])
events = pd.DataFrame(events, columns=["car_id", "stage", "attempt", "started_at", "ended_at", "labour_hours", "parts_cost_eur"])

for col in ["arrived_at", "ready_at"]:
    cars[col] = cars[col].dt.floor("min")
for col in ["started_at", "ended_at"]:
    events[col] = events[col].dt.floor("min")

centres.to_csv(OUT / "centres.csv", index=False)
cars.to_csv(OUT / "cars.csv", index=False)
events.to_csv(OUT / "stage_events.csv", index=False)
print(len(cars), "cars,", len(events), "stage events")
