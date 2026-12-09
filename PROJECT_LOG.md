# Project log: Olist delivery analytics

## Status
- Phase 1 (foundation): done. Pipeline, tests, config and pinned requirements committed.
- Phase 2 (SQL analysis): done. Q1 to Q7, each with a test. Q1 cross-checked against pandas.
- Phase 3 (model): done. Leakage-safe pipeline, chronological split, model comparison, review-capacity ranking, one untouched final test.
- Phase 4 (Streamlit app): done. Three pages (Overview, Where lateness happens, Risk ranking). Reads the saved model.
- Phase 5 (README, deployment): done. App deployed on Streamlit Community Cloud at https://olist-delivery-analysis.streamlit.app/. Deployed app reads precomputed exports and the committed model.
- Phase 6 (interview preparation): not started.

## Decisions
- Late = actual delivery date after estimated delivery date.
- 8 delivered orders with no delivery date are excluded.
- 22 orders had missing product weight. Zero weights (impossible) were treated as missing. Missing weights are flagged with weight_missing and filled inside the modelling Pipeline, using training data only.
- States with fewer than 100 orders are excluded from state rankings. Months with fewer than 100 delivered orders are excluded from the monthly trend.
- Q2 and Q4 count an order once per seller state or category it involves, so totals exceed 96,470 by design.
- Orders placed from September 2018 onward are excluded from modelling. Only 20 exist, none delivered. April to August 2018 are 97.5% to 98.9% delivered and are kept.
- Split: chronological. Earliest 70% of orders train, next 15% validate, last 15% test. Nothing is shuffled.
- Features (6 base plus 1 state feature): n_items, total_price, total_freight, total_weight_g, promised_days, same_state, seller_late_rate. Each is known at purchase time.
- seller_late_rate is a state-level rate, not a per-seller rate. For each order, it uses only earlier orders in the same state. If a state has fewer than 50 earlier orders, it uses the overall rate of all earlier orders.
- Model: logistic regression. Random forest was compared on the same splits and was weaker on PR-AUC and ROC-AUC, so it was not chosen.
- Cut-off: chosen by review capacity (top 1%, 5%, 10%, and so on), not by probability. Fixed probability cut-offs were rejected because most orders fell on one side of them.
- Final test: model and review rule frozen before the test run. The test period was scored once, and the result is reported as it is.
- Reproducibility: python run_pipeline.py rebuilds the database, model data, tests, comparison, review table and final test. Every reported number comes from this command.
- Seller concentration is calculated per seller-order pair, consistent with Q2 and Q4. The README must state this.
- Model weights (scaled, logistic regression, direction and strength): same_state 0.604 (fewer late), promised_days 0.558 (fewer late), seller_late_rate 0.321 (more late), total_freight 0.211 (more late), n_items 0.170 (fewer late), total_price 0.019, total_weight_g 0.007. Associations only, not causes.
- Continuous integration: GitHub Actions runs the data-free logic tests on every push. requirements.txt lists only the packages this project uses, so it installs on a clean Linux runner. The full pipeline (which needs the Olist CSVs) runs locally with run_pipeline.py.
- Seller history feature (per-seller late rate from earlier delivered orders, smoothed toward the overall rate with weight 20) was tested on validation and not adopted. PR-AUC fell from 0.1326 (state rate only) to 0.1255. Top-10 lift and ROC-AUC also fell. The experiment code remains in src/seller_history.py and src/seller_compare.py for transparency. The current model is unchanged.

## Verified numbers
- Overall late rate: 7,826 of 96,470 delivered orders with dates = 8.11%.
- pandas count was 96,478 before dropping 8 orders with no date. SQL excludes them.
- Monthly late rates range from 1.36% (2018-06) to 21.36% (2018-03). Highest spikes: 2017-11 (14.31%), 2018-02 (15.99%), 2018-03 (21.36%).
- Order volume grows from about 750 (2017-01) to over 7,000 per month (late 2017 and 2018), so part of the monthly change may reflect growth.
- Q2: MA has the highest late rate among large states (23.14%, 389 orders). SP has 68,635 orders at 8.74%.
- Q4: late rates by category range from about 4% to 8.75% across 52 categories. Product category alone does not explain the monthly spikes.
- Q5: average delivery is 11.18 days before the promise. Late orders miss by 9.55 days on average.
- Q6: the sellers with the most late orders are partly high-volume. Seller 8160… has a 16.58% late rate on 380 orders. Seller 3d87… has 5.92% on 1,064 orders.
- Q7: the highest-rate sellers reach 16% to 18% late, on 50 to 89 orders each. Q6 and Q7 identify different sellers.
- Q8 (seller concentration, counted per seller-order pair): 2,970 sellers. The top 10% of sellers (about 297) account for 72.77% of late seller-order pairs (5,708 of 7,844). Pairs differ from the 7,826 orders because orders with items from two sellers count once per seller. Concentration shows where late orders come from, not why.
- Validation, without the state feature: late rate 5.34%. Logistic regression PR-AUC 0.1204, ROC-AUC 0.7241. Random forest PR-AUC 0.1141.
- Validation, corrected state feature (delivery-time availability): logistic PR-AUC 0.1326, ROC-AUC 0.7199. Random forest PR-AUC 0.0980. Previously 0.1354 and 0.7218 (logistic) and 0.1082 (forest), which used purchase-time availability and were leaky.
- Review-capacity ranking on validation (base 5.34%): top 1% gives 22.8% late (lift 4.3). Top 10% gives 17.1% late (lift 3.2) and catches 32% of late orders.
- FINAL TEST (untouched, June to August 2018, 14,471 orders, base 6.61%): PR-AUC 0.0967, ROC-AUC 0.6023. Top 10% reviewed: 9.8% late (lift 1.48), catches 14.8% of late orders. Substantially weaker than validation. The model is a weak triage aid. Reported as-is.
- State feature check (corrected, delivery-time availability, validation): without state feature PR-AUC 0.1204, ROC-AUC 0.7241. With state feature PR-AUC 0.1326, ROC-AUC 0.7199. PR-AUC gain 0.012 clears the 0.01 rule, so the state feature is kept. ROC-AUC slightly lower, so the gain is concentrated at the top of the ranking.
- Seller history experiment (validation): baseline PR-AUC 0.1204, + state 0.1326, + state + seller history 0.1255. Seller history did not improve the model.

## Superseded results (do not quote)
- The 0.1394 validation PR-AUC came from a state feature that used training outcomes, including each order's own outcome. It was leaky and is replaced by the honest value of 0.1354.
- The model numbers from the random split (56.82% accuracy, 11.64% precision, 65.62% recall) are superseded by the chronological results.
- The 0.5-cut-off precision and recall on the expanding feature (6.42% precision, 95.47% recall) are not meaningful, because most orders land on one side of 0.5.
- Validation figures from purchase-time availability (0.1354 logistic, 0.1082 forest) are superseded by the corrected figures above.

## Interpretations (not proven)
- Spikes in November 2017 and early 2018 coincide with peak sales periods. Possible causes include carrier capacity, holidays or strikes. The dataset has no carrier or holiday data.
- The model's performance drops from validation to the final test period. Cause not established. In production it would need monitoring and retraining.

## Known limitations
- Historical public data. No carrier, route, holiday or per-seller history beyond the state rate.
- Same-state shipping is associated with fewer late orders. This is correlation, not proof of cause.
- An order with items from sellers in two states counts in both states.
- The model is a weak triage aid. It ranks orders better than chance, but its top 10% is only about 1.5 times as likely to be late on the final test period.

## Known issues
- Phase 3 and app code has tests for the data rules and model loading, but the data-dependent tests run only locally.
- requirements.txt was reduced to the packages this project uses. The earlier full environment freeze included Windows-only packages that broke the CI install.

## Open questions
- Why is MA so much later? Check carriers or distances once available. Not answerable from this dataset.
- How concentrated is the delivery problem? Partly answered by Q6 and Q7. A formal share-of-late-orders-by-top-sellers query is still missing.