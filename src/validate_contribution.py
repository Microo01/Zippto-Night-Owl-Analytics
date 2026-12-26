import duckdb
from scipy import stats

db = duckdb.connect(
    "data/processed/zippto.duckdb",
    read_only=True
)

df = db.execute(
    open("sql/12_contribution_validation.sql").read()
).df()

db.close()

control = df.loc[
    df.experiment_group == "control",
    "contribution"
]

treatment = df.loc[
    df.experiment_group == "free_delivery",
    "contribution"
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

critical = stats.t.ppf(0.975, result.df)

print("CUSTOMER RECORDS:", len(df))
print("Control contribution/customer:", control.mean())
print("Free Delivery contribution/customer:", treatment.mean())
print("Difference:", difference)
print("P-value:", result.pvalue)
print(
    "95% CI:",
    (
        difference - critical * se,
        difference + critical * se
    )
)