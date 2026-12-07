# Project log: Olist delivery analytics

## Status
- Phase 1 (foundation): done. Pipeline, tests and requirements committed.
- Phase 2 (SQL analysis): Q1 to Q3 done with tests. Q4 onward pending.
- Phase 3 (model): pending. Known issue: median fill uses full dataset (leakage). Fix to train-only median.

## Decisions
- Late = actual delivery date after estimated delivery date.
- 8 delivered orders with no delivery date are excluded.
- 22 orders had missing product weight. Zero weights (impossible) were treated as missing. Missing weights were filled with the median and flagged with weight_missing.
- States with fewer than 100 orders are excluded from state rankings.
- Months with fewer than 100 delivered orders are excluded from the monthly trend.
- Q2 and Q4 count an order once per seller state or product category it involves. An order with items from two states or categories appears in both. Totals therefore exceed 96,470 and are not meant to sum to the overall count.
- Orders placed from September 2018 onward are excluded from modelling. Only 20 orders exist, none delivered, so they are incomplete. April to August 2018 are 97.5% to 98.9% delivered and are kept.
- Model: logistic regression with the honest expanding state late rate. Chosen over random forest (weaker on PR-AUC and ROC-AUC). Cut-off is chosen by review capacity, not by probability.

## Verified numbers
- Overall late rate: 7,826 of 96,470 delivered orders with dates = 8.11%.
- pandas count was 96,478 before dropping 8 orders with no date. SQL excludes them.
- MA has the highest late rate among large states (23.14%, 389 orders). Investigate next.
- SP has 68,635 orders with an 8.74% late rate, close to the average.
- Monthly late rates range from 1.36% (2018-06) to 21.36% (2018-03).
- Highest spikes: 2017-11 (14.31%), 2018-02 (15.99%), 2018-03 (21.36%).
- Order volume grows from about 750 (2017-01) to over 7,000 per month (late 2017 and 2018), so part of the change may reflect growth, not performance.
- Q4 (product category, at least 100 orders, 52 categories): late rates range from about 4% to 8.75%. Spread is narrow, so product category alone does not explain the monthly spikes.
- Q5 (days vs promise, 96,470 delivered orders): average delivery is 11.18 days before the promise. Late orders miss by 9.55 days on average.
- Q6 (top 20 sellers by late order count, at least 50 orders): the largest late-order counts (49 to 63) come partly from high volume. Seller 8160… has a 16.58% late rate on 380 orders, while seller 3d87… has 5.92% on 1,064 orders. Rate and volume must be read together.
- Q7 (highest late rate, at least 50 orders): the worst sellers reach 16% to 18% late, on 50 to 89 orders each. Q6 and Q7 identify different sellers, so both lists are needed for review.
- Validation (chronological, last ~70% to 85% of orders): late rate 5.34%. Logistic regression PR-AUC 0.1204, ROC-AUC 0.7241, precision 9.38%, recall 69.73% at cut-off 0.5. Random forest PR-AUC 0.1141, ROC-AUC 0.6928. Logistic regression kept as the simpler model with comparable or better results.
- Added state-level late rate (calculated from training orders only). Logistic regression PR-AUC on validation rose from 0.1204 to 0.1394. Kept, since the gain exceeds the 0.01 rule. Not a per-seller rate. To be confirmed on test in Step 6.
- Risk ranking on chronological validation (base late rate 5.34%): top 1% reviewed gives 22.8% late (lift 4.3); top 10% gives 17.1% late (lift 3.2) and catches 32% of late orders. Fixed probability cut-offs were rejected because most orders fell on one side of them.
- FINAL TEST (untouched, June to August 2018, 14,471 orders, base late rate 6.61%): PR-AUC 0.0967, ROC-AUC 0.6023. Top 10% reviewed: 9.8% late (lift 1.48), catches 14.8% of late orders. Performance is substantially weaker than on validation (lift 3.20). Model is a weak triage aid. Reported as-is.
## Interpretations (not yet proven)
- Spikes in November 2017 and early 2018 coincide with peak sales periods. Possible causes include carrier capacity, holidays or strikes. The dataset has no carrier or holiday data, so these are unconfirmed.
- The final months may be incomplete, because late orders may not have been delivered when the data was collected. Check before claiming any trend at the end of the period.

## Model (baseline)
- Logistic regression, balanced class weights, 80/20 split.
- Accuracy 56.82%, precision 11.64%, recall 65.62%.
- Always predicting on-time gives 91.89% accuracy, so accuracy alone is misleading.

## Known limitations
- Historical public data, no carrier or route information.
- Same-state shipping is associated with fewer late orders. This is correlation, not proof of cause.
- An order with items from sellers in two states counts in both states.
- Monthly trends are based on purchase month, and volume changes sharply over time.
- Fixed: missing-weight median was calculated on all orders (750 g). It is now learned from training orders only (800 g), via a scikit-learn Pipeline in src/modelling.py.
- Earlier model numbers (56.82% accuracy, 11.64% precision, 65.62% recall) came from a random split and are superseded by the chronological results above.
- Model performance degrades from validation to the final test period. Cause not established. Monitoring and retraining would be needed in production.

## Open questions
- Why is MA so much later? Check carriers or distances once available.
- Do the monthly spikes come from product mix? Q4 (by category) tests this.
- Compare a second model before finalising the README.