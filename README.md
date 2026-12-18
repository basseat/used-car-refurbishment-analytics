# Refurbishment Review: Where Our Cars Lose Time and Money

*Prepared for the Production leadership team. Based on six months of refurbishment data from six centres (26,720 cars).*

> **Portfolio case study.** The data is synthetic and the centres (DE-1, FR-1, ...) are made up. It's written the way I would brief a production leadership team.

---

## The short version

- **The problem:** one car in eight (12%) has damage our inspection misses. We only find it later in the workshop. Each of these cars stays about **6 days longer**, needs extra labour, and is three times as likely to fail the final quality check.
- **What it costs:** about **€3.2m a year** in extra labour, money tied up in cars that aren't ready to sell, and workshop time we could use for other cars.
- **The ask:** approve a **three-month pilot** of better damage detection at inspection in DE-1, our largest centre. If it catches half the missed cases, it's worth about **€0.4m a year at DE-1** and **€1.6m a year** across the network.

---

## Decisions needed

| # | Decision | Owner | Value per year | What it takes |
|---|---|---|---|---|
| 1 | **Approve a three-month damage-detection pilot at DE-1** | Head of Production, DE-1 centre manager | €0.4m at DE-1, €1.6m if rolled out network-wide | Better inspection tooling (e.g. AI damage detection) at one centre, plus weekly tracking of the results |
| 2 | **Set a parts delivery target for IT-1** | Procurement, IT-1 centre manager | €130k, plus every car reaching sale about a day sooner | Agree a target of 1.9 days per car with suppliers (where DE-1 and FR-1 already are), or add a second supplier |
| 3 | **Run a two-week quality review at ES-1 before spending anything** | Quality lead, ES-1 centre manager | €55k, plus fewer quality issues reaching customers | No spend yet. Find out why 1 in 7 cars fails the final check there |
| 4 | **Review FR-1 paint capacity next quarter** | Head of Production | Not yet valued | The data is ready; it needs a capacity review |

---

## Why missed damage matters most

![Damage missed at inspection doubles the time a car spends in production](charts/01_late_found_damage.png)

A car with damage found late is held up twice: it waits for a second parts order, and it is far more likely to come back from quality control for rework. This holds even when we compare cars with the same level of damage, so the problem is *when* we find it, not just that these cars are in worse condition.

**Every missed case we catch at inspection is worth about €490:** around €210 in labour and money we no longer tie up, plus the margin from the workshop time it frees for another car. Our centres already run at 91 to 94% of capacity, so freed time means more cars sold without opening new space.

---

## How the three issues compare

![Catching damage at inspection is worth over 10x the next option](charts/03_scenario_impact.png)

The pilot value depends on how much missed damage it catches:

| Missed damage caught at inspection | Value per year (network) |
|---|---|
| 25% | €0.8m |
| **50% (base case)** | **€1.6m** |
| 75% | €2.4m |

Even the cautious case is worth six times the next-best fix.

![IT-1 waits about a day longer for parts than every other centre](charts/02_parts_wait_by_centre.png)

---

## What we'll track during the pilot

| Measure | DE-1 today | Pilot target |
|---|---|---|
| Cars with damage found after inspection | 12% | about 6% |
| Average days in production | 6.3 days | under 6 days |
| Cars failing the final quality check | 8% | below 7% |

If DE-1 hits these numbers after three months, we roll out centre by centre, starting with the busiest.

---

## If we do nothing

- Missed damage keeps costing about **€3.2m a year**.
- With centres at 91 to 94% capacity, growing volume means opening new capacity instead of using what we have better.
- IT-1 keeps adding about a day to every car it refurbishes.

---

## How confident are we?

- **Fair comparison:** the cost of missed damage is measured against cars with the same level of damage, so it isn't inflated by those cars simply being worse.
- **Conservative:** we assume the parts are still needed (just ordered earlier), and that only half the freed workshop time turns into extra sales.
- **One key assumption:** a car tied up in the workshop costs about €14 a day (0.08% of its purchase price, for depreciation and financing). If finance uses a different figure, the model updates instantly.
- **Not yet included:** the cost of the detection tooling itself. Every case caught is worth about €490, which gives a clear ceiling for what the pilot can cost.

---

## Try the numbers yourself

[`outputs/refurbishment_scenario_model.xlsx`](outputs/refurbishment_scenario_model.xlsx) opens in Excel or Google Sheets. Change the yellow cells (how much damage is caught, how much freed capacity is sold, target lead times) and every figure in this brief updates.

---

**Method, SQL and how to reproduce:** see [METHODOLOGY.md](METHODOLOGY.md)

Abdulbasit Ayoade · [LinkedIn](https://linkedin.com/in/abdulbasitayoade) · [Portfolio](https://portfolio-basit4.vercel.app)
