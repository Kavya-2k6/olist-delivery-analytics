# Olist Delivery Analytics

An analysis of late deliveries on the Olist Brazilian e-commerce marketplace. It answers one question: where do late deliveries happen, and how well can a simple model flag orders likely to be late?

**Status:** analysis, model, Streamlit app and deployment complete. Live app: https://olist-delivery-analysis.streamlit.app/

## Data

Olist public dataset (Kaggle), 9 CSV files covering about 99,000 orders, 113,000 items, 3,000 sellers, and their customers. The data is real, historical, and public. It does not include carrier, route, or holiday information.

## Method

- **Late delivery** is defined as the actual delivery date being after the estimated delivery date. Eight delivered orders with no delivery date are excluded.
- **SQL (SQLite):** eight documented queries in `sql/analysis.sql`, each with a test. The overall rate is cross-checked against pandas.
- **Model:** logistic regression on six order features plus one state-level late rate.
- **Availability rule:** every history-based feature uses only outcomes known at prediction time. An earlier order counts only if it was delivered before the current order was placed, so no order sees its own outcome or any outcome not yet delivered.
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

**Model weights (associations, not causes)**
- Same-state shipping (-0.600) and longer promised windows (-0.572) go with fewer late orders. Negative weights mean higher values go with fewer late orders.
- Freight (0.222) and the state-level late rate (0.141) go with more late orders.
- Item count (-0.173) goes with fewer late orders. Price and weight are close to zero.
- These weights are scaled, so they compare inputs with each other, not in real units.
- The risk scores are rankings, not probabilities. On the final test, the mean score is 0.59 against a 6.61% base late rate, so a score of 0.59 does not mean a 59% chance of lateness. Only the ranking is meaningful.

**Validation (base late rate 5.34%)**
- Without the state feature: PR-AUC 0.1204, ROC-AUC 0.7241.
- With the state feature (corrected, delivery-time availability): PR-AUC 0.1326, ROC-AUC 0.7199. The gain of 0.012 clears the 0.01 rule, so the feature is kept.
- Review-capacity ranking on validation: the top 10% of orders reviewed gives a 17.1% late rate (lift 3.2) and catches 32% of late orders.

**Experiment not adopted: per-seller history**
- A per-seller late rate, built from earlier delivered orders and smoothed toward the overall rate, was tested on validation. It lowered PR-AUC from 0.1326 to 0.1255, so it is not in the model. Its code remains in the repository for transparency.

**Final test (June to August 2018, 14,471 orders, base late rate 6.61%)**
- PR-AUC 0.0933, ROC-AUC 0.5972.
- Top 10% reviewed: 10.7% late, a lift of 1.62. The model catches 16.2% of late orders.

The final test is weaker than validation. The model is a weak triage aid. It ranks orders better than chance, but it is not reliable enough to act on alone.

**Correction note.** Earlier versions of this project reported a final test PR-AUC of 0.0967 and a validation PR-AUC of 0.1354. Both came from a state feature that used purchase time, which let some orders see outcomes not yet delivered. The corrected figures above replace them.

## Streamlit app

Three pages, run with `streamlit run app/streamlit_app.py`:
- **Overview:** headline numbers and the monthly late-rate trend, from precomputed exports.
- **Where lateness happens:** seller state and product category rankings, with the minimum-volume rule stated on the page, from precomputed exports.
- **Risk ranking:** the review table for the final test, with the saved model scoring the test orders live. The page labels the scores as rankings and the weights as associations.
The deployed app reads the committed exports and model, so it does not need the raw CSVs.

## Limitations

- Historical public data, with no carrier, route, or holiday information.
- Same-state shipping is associated with fewer late orders. This is correlation, not proof of cause.
- The model degrades from validation to the final test period. The cause is not established.
- Sellers are anonymous IDs, so results describe seller behaviour in the data, not named companies.
- The GitHub Actions workflow runs only the data-free logic tests. The full pipeline runs locally, because the raw data is not stored in the repository.

## How to run

```
git clone https://github.com/Kavya-2k6/olist-delivery-analytics.git
cd olist-delivery-analytics
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

To run the app from the committed exports, no further steps are needed:

```
streamlit run app/streamlit_app.py
```

To rebuild everything from the raw data, download the Olist dataset from Kaggle, place the nine CSV files in a `data/` folder, and run:

```
python run_pipeline.py
```

This rebuilds the database, the model data, the tests, the comparison, the review table, the final test, the saved model, and the exports. Every number above comes from this command.

**Docker (optional):** the image is built from a local `wheels/` folder of Linux packages, created with `pip download -r requirements.txt -d wheels --platform manylinux2014_x86_64 --platform manylinux_2_28_x86_64 --platform manylinux_2_24_x86_64 --platform manylinux_2_17_x86_64 --platform any --python-version 3.13 --only-binary=:all: `. Then run `docker build -t olist-app .` and `docker run -p 8501:8501 olist-app`. Because `wheels/` is not stored in Git, the image cannot be built from the repository alone.