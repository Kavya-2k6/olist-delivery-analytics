# Project log: Olist delivery analytics

## Status
- Phase 1 (foundation): done. Pipeline, tests, config and pinned requirements committed.
- Phase 2 (SQL analysis): done. Q1 to Q8, each with a test. Q1 cross-checked against pandas.
- Phase 3 (model): done. Leakage-safe pipeline, chronological split, model comparison, review-capacity ranking, one final test.
- Phase 4 (Streamlit app): done. Three pages (Overview, Where lateness happens, Risk ranking). Analytics pages read precomputed exports. The risk page scores test orders live with the saved model.
- Phase 5 (README, deployment): done. Live at https://olist-delivery-analysis.streamlit.app/. CI runs the data-free logic tests on every push.
- Optional Docker: done. Image builds and runs the Streamlit app locally on port 8501. Build depends on a local wheels/ folder (see Decisions).

## Decisions
- Late = actual delivery date after estimated delivery date. Eight delivered orders with no delivery date are excluded.
- 22 orders had missing or zero product weight. Zero is impossible, so both are treated as missing and flagged with weight_missing. Missing values are filled only inside the modelling Pipeline, using training data.
- States with fewer than 100 orders are excluded from state rankings. Months with fewer than 100 delivered orders are excluded from the monthly trend.
- Q2, Q4 and Q8 count an order once per seller state, category or seller it involves. Totals exceed 96,470 by design, and the README states this.
- Orders placed from September 2018 onward are excluded. Only 20 exist, none delivered. April to August 2018 are 97.5% to 98.9% delivered and are kept.
- Split: chronological. Earliest 70% of orders train, next 15% validate, last 15% test. Nothing is shuffled.
- Availability rule for all history-based features: an earlier order's outcome counts only if it was delivered strictly before the current order was placed. The order's own outcome is never used. This replaced an earlier purchase-time rule, which was leaky.
- Features (6 base plus 1 state feature): n_items, total_price, total_freight, total_weight_g, promised_days, same_state, seller_late_rate. Each is known at purchase time.
- seller_late_rate is a state-level rate. For each order, it uses only earlier outcomes in the same state that were known at placement. If a state has fewer than 50 such outcomes, it uses the overall rate of all outcomes known at that time.
- Model: logistic regression. Random forest was compared on identical splits and was weaker on PR-AUC and ROC-AUC, so it was not chosen.
- Cut-off: chosen by review capacity (top 1%, 5%, 10%), not by probability. Fixed probability cut-offs were rejected because most orders fell on one side of them.
- Final test: model and review rule frozen before the test run. The test period was scored once. The later corrected run is a correction of that result, not a new untouched holdout, because the period had already been seen.
- Reproducibility: python run_pipeline.py rebuilds the database, model data, tests, comparison, review table, final test, saved model and exports. Every reported number comes from this command.
- Seller concentration is calculated per seller-order pair, consistent with Q2 and Q4.
- Seller for each order in the modelling table is the seller of its lowest-numbered item. This affects 1,278 multi-seller orders (about 1.3%). No existing column changed.
- Per-seller history feature (per-seller late rate from earlier delivered orders, smoothed toward the overall rate with weight 20) was tested on validation and not adopted. PR-AUC fell from 0.1326 to 0.1255. Its code remains in src/seller_history.py and src/seller_compare.py for transparency. The current model does not use it.
- Continuous integration: GitHub Actions runs the data-free logic tests on every push. requirements.txt lists only the packages this project uses, so it installs on a clean Linux runner.
- Deployment: the deployed app reads committed exports in data_export/ and the committed model in models/. It does not need the raw CSVs or olist.db.
- Docker: the Dockerfile builds the app from the Python 3.13 slim base image. Packages install from a local wheels/ folder (created with pip download for Linux), because the home network repeatedly dropped package downloads during a normal install. wheels/ is not in Git, so the image cannot be built from the repository alone. Rebuilding from requirements.txt on a stable network would remove this dependency.
## Verified numbers
- Overall late rate: 7,826 of 96,470 delivered orders with dates = 8.11%. pandas counted 96,478 before dropping 8 orders with no date; SQL excludes them.
- Monthly late rates range from 1.36% (2018-06) to 21.36% (2018-03). Highest spikes: 2017-11 (14.31%), 2018-02 (15.99%), 2018-03 (21.36%).
- Order volume grows from about 750 (2017-01) to over 7,000 per month (late 2017 and 2018), so part of the monthly change may reflect growth.
- Q2: MA has the highest late rate among large seller states (23.14%, 389 orders). SP has 68,635 orders at 8.74%.
- Q4: late rates by category range from about 4% to 8.75% across 52 categories.
- Q5: average delivery is 11.18 days before the promise. Late orders miss by 9.55 days on average.
- Q6: the sellers with the most late orders are partly high-volume. Seller 8160… has a 16.58% late rate on 380 orders. Seller 3d87… has 5.92% on 1,064 orders.
- Q7: the highest-rate sellers reach 16% to 18% late, on 50 to 89 orders each. Q6 and Q7 identify different sellers.
- Q8: 2,970 sellers. The top 10% (about 297) account for 72.77% of late seller-order pairs (5,708 of 7,844).
- Validation, without the state feature: late rate 5.34%. Logistic PR-AUC 0.1204, ROC-AUC 0.7241.
- Validation, with the corrected state feature: logistic PR-AUC 0.1326, ROC-AUC 0.7199. Random forest PR-AUC 0.0980.
- State feature check: PR-AUC gain of 0.012 over the no-state baseline clears the 0.01 rule, so the state feature is kept. ROC-AUC is slightly lower, so the gain is concentrated at the top of the ranking.
- Review-capacity ranking on validation: top 10% gives 17.1% late (lift 3.2) and catches 32% of late orders.
- Seller history experiment (validation): baseline PR-AUC 0.1204, plus state 0.1326, plus state and seller history 0.1255. Not adopted.
- FINAL TEST (corrected feature, June to August 2018, 14,471 orders, base 6.61%): PR-AUC 0.0933, ROC-AUC 0.5972. Top 10% reviewed: 10.7% late (lift 1.62), catches 16.2% of late orders. Weaker than validation. The model is a weak triage aid. Reported as-is.
- Model weights (scaled logistic coefficients, corrected model): same_state -0.600 (fewer late), promised_days -0.572 (fewer late), total_freight 0.222 (more late), n_items -0.173 (fewer late), seller_late_rate 0.141 (more late), total_price 0.014, total_weight_g -0.003. Negative means higher values go with fewer late orders. Associations only, not causes.
- Risk score distribution on the final test (14,471 orders): mean 0.59, median 0.60, range 0.04 to 1.00. Scores are rankings, not probabilities.

## Superseded results (do not quote)
- Validation PR-AUC 0.1394 and 0.1354 (logistic) and 0.1082 (forest), and final test PR-AUC 0.0967 and ROC-AUC 0.6023. These came from state features that used purchase time, which let some orders see outcomes not yet delivered.
- Model numbers from the random split (56.82% accuracy, 11.64% precision, 65.62% recall).
- The 0.5-cut-off precision and recall on the expanding feature (6.42% and 95.47%). Not meaningful, because most orders land on one side of 0.5.
- Earlier model weights before the availability correction: seller_late_rate 0.321, same_state 0.604, promised_days 0.558, freight 0.211, n_items 0.170. Superseded by the corrected weights.

## Interpretations (not proven)
- Spikes in November 2017 and early 2018 coincide with peak sales periods. Possible causes include carrier capacity, holidays or strikes. The dataset has no carrier or holiday data.
- The model's performance drops from validation to the final test period. Cause not established. In production it would need monitoring and retraining.
- Per-seller history did not help. A possible reason is that most sellers have few delivered orders before any given order, so the smoothed rate mostly reflects the overall rate. Not tested further.

## Known limitations
- Historical public data. No carrier, route, holiday, or per-seller history beyond the state rate.
- Same-state shipping is associated with fewer late orders. This is correlation, not proof of cause.
- An order with items from sellers in two states counts in both states.
- The model is a weak triage aid. It ranks orders better than chance, but its top 10% is only about 1.6 times as likely to be late on the final test period.
- Model risk scores are rankings, not probabilities.

## Known issues
- build_model_data.py still fills missing weights with the full-dataset median at source. The modelling Pipeline overrides this for training, so results are unaffected. The source fix (remove the fill, keep the flag) is outstanding.
- Data-dependent tests run only locally. CI runs the data-free logic tests.
- requirements.txt was reduced to the packages this project uses. The earlier full environment freeze included Windows-only packages that broke the CI install.

## Open questions
- Why is MA so much later? Not answerable from this dataset.
- How concentrated is the delivery problem by seller? Answered by Q6, Q7 and Q8, though the causes remain open.