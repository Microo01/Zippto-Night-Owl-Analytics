
# 🌙 ZIPTTO NIGHT OWL
## Night-Time Delivery Experiment & Business Impact Analysis

### Project Overview

This project evaluates the business impact of a Free Delivery experiment conducted for Zippto's Night Owl customers.

The objective is to understand whether offering free delivery increases customer activity and revenue, and whether the additional activity creates sustainable contribution.

The analysis combines SQL-based data analysis, customer-level statistical testing, contribution margin modelling and an interactive Streamlit dashboard.

### Business Problem

Zippto wants to understand whether Free Delivery should be introduced for night-time customers.

The key business questions are:

1. How does night-time order behaviour differ from daytime behaviour?
2. Does Free Delivery increase customer ordering activity?
3. Does Free Delivery improve customer-level net GMV?
4. What is the impact on contribution per customer?
5. Is the observed difference statistically significant?
6. Should Zippto implement Free Delivery for all Night Owl customers?

### Dataset

The project uses the supplied datasets:

- orders.csv
- customers.csv
- stores.csv
- riders.csv
- experiment_assignment.csv
- cost_rider_by_hour.csv
- cost_sheet.json
- questions.md

The cleaned analysis includes 316,981 delivered orders and an experiment assignment cohort of 42,000 customers.

### Technology Stack

- Python
- SQL
- DuckDB
- Pandas
- SciPy
- Plotly
- Streamlit
- Matplotlib

### Analysis Workflow

1. Data cleaning and validation
2. Exploratory data analysis
3. Day vs Night performance analysis
4. Customer behaviour analysis
5. Experiment group comparison
6. Pre-experiment baseline analysis
7. Statistical significance testing
8. Contribution margin calculation
9. Fixed night-store cost allocation
10. Interactive dashboard development

### Key Findings

#### 1. Night-Time Operations

- Total delivered orders: 316,981
- Night orders: 29,343
- Night order share: 9.26%
- Day average delivery time: 9.12 minutes
- Night average delivery time: 12.51 minutes

#### 2. Customer Activity

Free Delivery customers showed higher average order growth.

- Control order change per customer: 0.6573
- Free Delivery order change per customer: 0.7931
- Difference: +0.1358 orders per customer
- P-value: 0.00000441

#### 3. Net GMV Impact

- Control net GMV change per customer: ₹292.95
- Free Delivery net GMV change per customer: ₹376.25
- Difference: +₹83.30 per customer
- P-value: 0.00000217

#### 4. Contribution Impact

- Control contribution per customer: ₹316.41
- Free Delivery contribution per customer: ₹301.97
- Difference: -₹14.45 per customer
- P-value: 0.00000390

### Statistical Methodology

Welch's independent two-sample t-test was used to compare customer-level outcomes between Control and Free Delivery groups.

A 5% significance level was used.

The analysis evaluates:

- Change in delivered orders per customer
- Change in net GMV per customer
- Contribution per assigned customer

### Business Recommendation

Free Delivery improves measured customer activity and net GMV, but reduces contribution per assigned customer.

Therefore, unconditional Free Delivery is not recommended based on the current contribution model.

Zippto should investigate a targeted Free Delivery strategy and evaluate customer segments, delivery economics and incremental profitability before a broader rollout.

### Interactive Dashboard

The Streamlit dashboard provides four sections:

1. Executive Overview
2. Day vs Night
3. Experiment Analysis
4. Contribution Analysis

### How to Run the Project

Clone or download the project and open its root directory.

Install dependencies:

```bash
python -m pip install duckdb pandas scipy streamlit plotly matplotlib
```

Run the dashboard:

```bash
python -m streamlit run dashboard/app.py
```

The dashboard reads the processed DuckDB database from:

`data/processed/zippto.duckdb`

### Important Methodological Notes

- The source order dataset contains delivered orders. Therefore, customer incidence refers to customers with at least one delivered order, not all customers who placed an order.
- Night-time analysis uses the defined 00:00–03:59 window.
- Contribution estimates depend on the supplied cost assumptions, including packaging, rider costs and fixed night-store costs.
- Statistical significance does not by itself establish business profitability or prove that every observed difference is caused by the intervention.

### Project Objective

To transform operational and experimental data into evidence-based business recommendations for sustainable night-time delivery growth.

---
**ZIPTTO NIGHT OWL ANALYTICS PROJECT**


## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Microo01/Zippto-Night-Owl-Analytics.git
cd Zippto-Night-Owl-Analytics
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Add the Dataset

Obtain the authorized competition datasets and arrange them as follows:

- data/raw/orders.csv
- data/raw/stores.csv
- data/raw/customers.csv
- data/raw/riders.csv
- data/raw/experiment_assignment.csv
- data/raw/cost_rider_by_hour.csv
- data/raw/cost_sheet.json

### 5. Clean the Data

```bash
python src/clean_data.py
```

### 6. Build the Database

```bash
python src/load_database.py
```

### 7. Launch the Dashboard

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser.

**Note:** Competition datasets and generated database files are excluded from this public repository.
