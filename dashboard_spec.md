# C. Dashboard Specification — Regional Delivery SLA Dashboard (Tableau, text specification)

All figures below come from `sql/` and `analysis.py` output on the cleaned,
delivered orders (19,772 orders, 2–29 November 2026). On time means
`delivery_minutes <= 10`. Target: 90% compliance in every city.

## C1. Five worksheets

| # | Worksheet | Question answered | Chart type | Columns shelf | Rows shelf | Marks (colour) | Filters | Values the view shows |
|---|---|---|---|---|---|---|---|---|
| 1 | Compliance big number | Are we meeting the 90% promise overall? | Text / KPI big number | — (single measure) | — | Text coloured red below 90%, green at or above | City (all), status = delivered | 84.26% overall (16,659 of 19,772 on time); gap to target −5.74 points; Mumbai 83.60%, Bengaluru 84.92% when the City filter is applied |
| 2 | Compliance by week | Is compliance getting better or worse over the four weeks? | Line chart with markers | Week (1–4) | Compliance % | Line coloured by city when City filter splits; reference line at 90% | City (all), status = delivered | Week 1: 86.51%, week 2: 85.52%, week 3: 83.73%, week 4: 81.26% — falling every week, below target throughout |
| 3 | Compliance by day-part | At what time of day do we miss the promise? | Bar chart | Day-part (Morning 07–10, Midday 11–14, Afternoon 15–18, Evening 19–21, Night 22–23) | Compliance % | Bars red below 90%, green at or above; Evening bar labelled with late orders | City (all), status = delivered | Morning 92.19%, Midday 92.62%, Afternoon 92.83%, Evening 70.26% (2,197 late of 7,387), Night 92.89% |
| 4 | Compliance by cluster | Which dark-store clusters miss the promise? | Horizontal bar chart, sorted worst first | Compliance % | Cluster (8, grouped by city) | Green at or above 90%, red below — all eight bars are red, none reaches target | City (all), status = delivered, Top-N parameter (see C2) | Whitefield 74.46%, Lower Parel 83.43%, Andheri West 83.62%, Powai 83.66%, Bandra 83.72%, Koramangala 88.31%, Indiranagar 88.50%, HSR Layout 88.53% |
| 5 | Compliance by category | Which product categories miss the promise? | Bar chart, sorted worst first | Category (6) | Compliance % | Bars red below 90%, green at or above | City (all), status = delivered | Fruits & Vegetables 80.07%, Ice Cream & Frozen 83.07%, Personal Care & Household 84.82%, Grocery & Staples 85.56%, Dairy & Bakery 85.95%, Snacks & Beverages 86.06% |

## C2. Interactivity

- **City filter:** one filter on `city` (All / Mumbai / Bengaluru), applied to
  all five worksheets ("Apply to Worksheets → All Using This Data Source"), so
  every view always describes the same orders. Default: All.
- **Top-N parameter:** integer parameter "Top N clusters", current value **5**,
  allowable range **3 to 8**. A calculated field ranks clusters by excess late
  orders (late orders − orders × overall late rate 15.74%) and the cluster
  worksheet keeps only clusters with rank ≤ Top N. At the current value 5 it
  shows Whitefield (+242.9 excess), Lower Parel (+21.0), Andheri West (+15.7),
  Powai (+14.7) and Bandra (+13.4); the three Bengaluru clusters with negative
  excess (−100.4 to −105.7) are hidden until N is raised.
- **Annotations (exact text):**
  1. *Mark annotation* on the Evening bar (worksheet 3): "Evening 19–21: 70.26%
     compliance, 2,197 late orders — about 1,034 more late orders than the
     overall late rate predicts."
  2. *Point annotation* on the week 4 point (worksheet 2): "Week 4: 81.26%,
     down 5.25 points from week 1 (86.51%)."
  3. *Area annotation* covering the cluster bars (worksheet 4): "No cluster
     reaches the 90% target; Whitefield (74.46%) stands apart from the other
     seven (83.43%–88.53%)."

## C3. Layout and refresh

Placement order on the 1200 × 768 canvas:

1. Title and City filter (top strip) — the reader sets the scope first.
2. Compliance big number (top-left) — the headline answer against the 90% target.
3. Compliance by week (top-right) — trend next, because it is falling.
4. Compliance by day-part (middle-left) — the largest bottleneck (Evening).
5. Compliance by cluster with Top-N control (middle-right) — where to act.
6. Compliance by category (bottom, full width) — supporting detail.
7. Footnote: definitions, period, delivered-orders basis — so numbers are not misread.

Order reason: headline first, then trend, then the three diagnostic cuts from
largest to smallest impact, so the review reads top-down from "how bad" to "where".

**Refresh: daily, before the morning operations review.** The source is a
four-week order extract; compliance moves slowly (weekly figures moved about
1–2.5 points per week), so real-time refresh would add extract, compute and
licence cost and dashboard load for decisions that are taken daily or weekly,
not minute by minute. Daily refresh keeps every figure at most one day old at
a fraction of the cost.
