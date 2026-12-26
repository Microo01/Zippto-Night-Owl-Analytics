
import math
from scipy import stats

tests = [
    {
        "name": "Order change",
        "n1": 20902,
        "mean1": 0.6573,
        "sd1": 2.9841,
        "n2": 21098,
        "mean2": 0.7931,
        "sd2": 3.0746
    },
    {
        "name": "Net GMV change",
        "n1": 20902,
        "mean1": 292.95,
        "sd1": 1784.18,
        "n2": 21098,
        "mean2": 376.25,
        "sd2": 1819.35
    }
]

print("\n========== WELCH T-TEST RESULTS ==========\n")

for test in tests:
    n1 = test["n1"]
    n2 = test["n2"]
    m1 = test["mean1"]
    m2 = test["mean2"]
    s1 = test["sd1"]
    s2 = test["sd2"]

    difference = m2 - m1

    se = math.sqrt(s1**2 / n1 + s2**2 / n2)

    t_stat = difference / se

    df = (s1**2/n1 + s2**2/n2)**2 / (
        (s1**2/n1)**2/(n1-1) +
        (s2**2/n2)**2/(n2-1)
    )

    p_value = 2 * stats.t.sf(abs(t_stat), df)

    critical_value = stats.t.ppf(0.975, df)

    lower = difference - critical_value * se
    upper = difference + critical_value * se

    print("Metric:", test["name"])
    print("Difference:", round(difference, 4))
    print("T-statistic:", round(t_stat, 4))
    print("P-value:", f"{p_value:.8f}")
    print("95% Confidence Interval:", (round(lower, 4), round(upper, 4)))

    if p_value < 0.05:
        print("Result: Statistically Significant")
    else:
        print("Result: Not Statistically Significant")

    print("------------------------------------")
