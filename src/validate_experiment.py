
import duckdb
import pandas as pd
from scipy import stats

db = duckdb.connect(
    "data/processed/zippto.duckdb",
    read_only=True
)

df = db.execute(
    open("sql/11_statistical_validation.sql").read()
).df()

db.close()

df["order_change"] = (
    df["experiment_orders"] - df["previous_orders"]
)

df["gmv_change"] = (
    df["experiment_net_gmv"] - df["previous_net_gmv"]
)

print("\nCUSTOMER RECORDS:", len(df))

for metric in ["order_change", "gmv_change"]:

    control = df.loc[
        df.experiment_group == "control", metric
    ]

    treatment = df.loc[
        df.experiment_group == "free_delivery", metric
    ]

    result = stats.ttest_ind(
        treatment,
        control,
        equal_var=False
    )

    difference = treatment.mean() - control.mean()

    se = (
        treatment.var(ddof=1) / len(treatment)
        + control.var(ddof=1) / len(control)
    ) ** 0.5

    df_welch = result.df
    critical = stats.t.ppf(0.975, df_welch)

    print("\nMETRIC:", metric)
    print("Control mean:", control.mean())
    print("Free Delivery mean:", treatment.mean())
    print("Difference:", difference)
    print("P-value:", result.pvalue)
    print(
        "95% CI:",
        (difference - critical * se,
         difference + critical * se)
    )
