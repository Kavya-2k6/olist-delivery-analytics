# Project log: Olist delivery analytics

## Status
- Phase 1 (foundation): done. Pipeline, tests and requirements committed.
- Phase 2 (SQL analysis): Q1 and Q2 done with tests. Q3 onward pending.
- Phase 3 (model): pending. Known issue: median fill uses full dataset (leakage). Fix to train-only median.

## Decisions
- Late = actual delivery date after estimated delivery date.
- 8 delivered orders with no delivery date are excluded.
- 22 orders had missing product weight. Zero weights (impossible) were treated as missing. Missing weights were filled with the median and flagged with weight_missing.
- States with fewer than 100 orders are excluded from state rankings.

## Verified numbers
- Overall late rate: 7,826 of 96,470 delivered orders with dates = 8.11%.
- pandas count was 96,478 before dropping 8 orders with no date. SQL excludes them.
- MA has the highest late rate among large states (23.14%, 389 orders). Investigate next.
- SP has 68,635 orders with an 8.74% late rate, which is close to the average.

## Model (baseline)
- Logistic regression, balanced class weights, 80/20 split.
- Accuracy 56.82%, precision 11.64%, recall 65.62%.
- Always predicting on-time gives 91.89% accuracy, so accuracy alone is misleading.

## Known limitations
- Historical public data, no carrier or route information.
- Same-state shipping is associated with fewer late orders. This is correlation, not proof of cause.
- An order with items from sellers in two states counts in both states.

## Open questions
- Why is MA so much later? Check carriers or distances once available.
- Compare a second model before finalising the README.