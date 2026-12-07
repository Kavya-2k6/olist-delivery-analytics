# Olist Delivery Analytics

An analysis of late deliveries on the Olist Brazilian e-commerce marketplace. It answers one question: where do late deliveries happen, and how well can a simple model flag orders likely to be late?

**Status:** analysis, model, Streamlit app and deployment complete.
## Data

Olist public dataset (Kaggle), 9 CSV files covering about 99,000 orders, 113,000 items, 3,000 sellers, and their customers. The data is real, historical, and public. It does not include carrier, route, or holiday information.

## Method

- **Late delivery** is defined as the actual delivery date being after the estimated delivery date. Eight delivered orders with no delivery date are excluded.
- **SQL (SQLite):** eight documented queries in `sql/analysis.sql`, each with a test. The overall rate is cross-checked against pandas.
- **Model:** logistic regression on six order features plus one state-level late rate. The state rate uses only earlier orders, so no order sees its own outcome or any future one.
- **Validation:** chronological split. The earliest 70% of orders train the model, the next 15% validate, and the final 15% test. Nothing is shuffled.
- **Comparison:** logistic regression and random forest on identical splits. Logistic regression was kept because it was no weaker and is easier to explain.
- **Cut-off:** chosen by review capacity (top 1%, 5%, 10% of orders), not by probability.
- **Counting rule:** seller-state, category and seller-concentration results count an order once per seller state, category or seller it involves. Totals therefore exceed 96,470 by design.

## Results

**SQL findings**
- 8.11% of delivered orders (7,826 of 96,470) were late.
- Monthly late rates ranged from 1.36% to 21.36%. The highest months were November 2017 and February to March 2018. The data does not show why.
- Product category explains little: category late rates ranged from about 4% to 8.75%.
- On average, orders arrive 11.18 days before the promise. Late orders miss it by 9.55 days.
- Lateness is concentrated by seller. The top 10% of sellers account for 72.77% of late seller-order pairs (5,708 of 7,844). This is counted per seller-order pair, so it differs slightly from the 7,826 late orders. It shows where late orders come from, not why.
- The highest-rate sellers reach 16% to 18% late. The sellers with the most late orders are partly high-volume, so rate and volume need to be read together.
- Maranhão (MA) has the highest late rate among large seller states (23.14%). The data cannot explain why.

**Model (validation, base rate 5.34%)**
- PR-AUC 0.1354 against a base of 0.0534. A real improvement, but modest.
- Ranking orders by risk and reviewing the top 10% gives a 17.1% late rate, about 3.2 times the base, and catches 32% of late orders.

**Model weights (associations, not causes)**
- Same-state shipping (0.604) and longer promised windows (0.558) go with fewer late orders.
- The state-level late rate (0.321) goes with more late orders.
- Freight (0.211) goes with more late orders. Item count (0.170) goes with fewer. Price and weight are close to zero.
- These weights are scaled, so they compare inputs with each other, not in real units.
- The risk scores are rankings, not probabilities. The mean score is about 0.60 against a 6.61% base late rate, so a score of 0.60 does not mean a 60% chance of lateness. Only the ranking is meaningful.

**Final test (untouched, June to August 2018, 14,471 orders, base rate 6.61%)**
- PR-AUC 0.0967, ROC-AUC 0.6023.
- Top 10% reviewed: 9.8% late, a lift of 1.48. The model catches 14.8% of late orders.

The test result is much weaker than validation. The model is a weak triage aid. It ranks orders better than chance, but it is not reliable enough to act on alone.

## Streamlit app
**Live app:** https://olist-delivery-analysis.streamlit.app/
Three pages, run with `streamlit run app/streamlit_app.py`:
- **Overview:** headline numbers and the monthly late-rate trend.
- **Where lateness happens:** seller state and product category rankings, with the minimum-volume rule stated on the page.
- **Risk ranking:** the review table for validation and the final test, side by side. Validation is marked as used for building the saved model. The page labels the model as a weak triage aid and shows the model weights as associations.

The app reads the same database and the same saved model as the analysis, so its numbers match the README.

## Limitations

- Historical public data, with no carrier, route, or holiday information.
- Same-state shipping is associated with fewer late orders. This is correlation, not proof of cause.
- The model degrades from validation to the final test period. The cause is not established.
- Sellers are anonymous IDs, so results describe seller behaviour in the data, not named companies.
- The GitHub Actions workflow runs only the data-free logic tests. The full pipeline runs locally, because the data is not stored in the repository.

## How to run

```
git clone https://github.com/Kavya-2k6/olist-delivery-analytics.git
cd olist-delivery-analytics
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Download the Olist dataset from Kaggle and place the nine CSV files in a `data/` folder. Then run:

```
python run_pipeline.py
```

This rebuilds the database, the model data, the tests, the model comparison, the review table, the final test, and the saved model file used by the app. Every number above comes from this command.

Then start the app:

```
streamlit run app/streamlit_app.py
```