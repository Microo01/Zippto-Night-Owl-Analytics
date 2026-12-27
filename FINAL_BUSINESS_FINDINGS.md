# ZIPPTO NIGHT OWL — ROUND 2
## Business Analysis & Experiment Evaluation

**Project:** Night Owl Free Delivery Experiment
**Experiment analysis period:** 28 September 2026 – 22 November 2026
**Operational dataset coverage:** 3 August 2026 – 22 November 2026
**Analysis type:** Customer Behaviour, Experiment Evaluation & Contribution Margin Analysis

---

# 1. Executive Summary

This project evaluates whether Zippto's Free Delivery strategy improves business performance during its Night Owl operating hours.

The analysis compares two experiment groups:

- **Control:** Customers under the standard delivery-fee model.
- **Free Delivery:** Customers assigned to the free-delivery experiment.

The analysis indicates that Free Delivery increased delivered-order activity and net GMV per assigned customer. These improvements were statistically significant in customer-level comparisons.

However, the contribution-margin analysis shows that the Control group generated higher contribution per customer and per order.

**Business recommendation:** Avoid a universal Free Delivery rollout in its current form. Investigate targeted promotions and further experiments that balance customer growth with contribution profitability.

# 2. Business Problem

Zippto needs to understand whether offering Free Delivery during Night Owl hours creates sustainable business value.

Increasing orders and GMV alone does not guarantee profitability. Delivery-fee revenue, rider expenses, packaging costs, refunds and fixed night-store operating costs must also be considered.

The key business question is:

**Does Free Delivery generate enough incremental customer activity and revenue to compensate for the additional operating costs and lost delivery-fee revenue?**

# 3. Objectives

1. Understand order and revenue patterns.
2. Analyse delivery performance across hours and cities.
3. Understand customer purchasing behaviour.
4. Compare Control and Free Delivery experiment groups.
5. Evaluate statistical significance of customer-level changes.
6. Calculate contribution margin after operating costs.
7. Develop a data-driven business recommendation.

# 4. Data and Methodology

The analysis uses the supplied Zippto competition datasets:

- Orders
- Customers
- Stores
- Riders
- Experiment Assignment
- Rider Cost by Hour
- Cost Sheet
- Refund Records

**Tools used:**
- Python
- DuckDB
- SQL
- Statistical testing with SciPy

The workflow includes data loading, cleaning, exploratory analysis, customer-level aggregation, experiment comparison, statistical testing and contribution-margin calculation.

The analysis uses 42,000 assigned customers: 20,902 Control and 21,098 Free Delivery.

# 5. Key Business Findings

## 5.1 Order and Revenue Analysis (Full Dataset: 3 August–22 November 2026)

| Metric | Night | Day |
|---|---:|---:|
| Orders | 29,343 | 287,638 |
| GMV | ₹1,39,40,154.26 | ₹16,56,91,051.94 |
| Net revenue before operating costs | ₹1,36,22,075.32 | ₹16,23,01,770.07 |
| Average order value | ₹475.08 | ₹576.04 |

Night orders have a lower average order value than day orders. This makes delivery economics especially important during Night Owl operations.

## 5.2 Delivery Performance

- Total delivered orders: 316,981
- Average delivery time: 9.44 minutes
- Average promised delivery time: 10.46 minutes
- Delayed orders: 32.18%
- On-time orders: 67.82%

Night orders have an average delivery time of 12.51 minutes, compared with 9.12 minutes during the day.

This highlights the operational challenges of late-night delivery.

## 5.3 Customer Analysis

- Unique customers: 40,334
- Total delivered orders: 316,981
- Average orders per customer: 7.86
- Frequent customers (6+ orders): 58.84%
- Occasional customers: 34.41%
- One-time customers: 6.75%

The customer base contains a substantial proportion of frequent purchasers, making customer-level experiment evaluation important.

# 6. Experiment Evaluation

## 6.1 Experiment Group Comparison

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned customers | 20,902 | 21,098 |
| Customers with delivered orders | 18,698 | 18,882 |
| Delivered orders | 85,101 | 88,625 |
| Average orders/customer | 4.071 | 4.201 |
| Average GMV/customer | ₹2,272.46 | ₹2,346.43 |
| Average order value | ₹558.15 | ₹558.59 |

Free Delivery generated 3,524 additional delivered orders compared with Control.

The proportion of assigned customers with at least one delivered order was approximately 89.46% in Control and 89.50% in Free Delivery.

This measure represents delivered-order incidence, not conversion from all placed orders.

## 6.2 Pre-Experiment Balance

Before the experiment, the two groups had similar purchasing behaviour.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Average previous orders | 3.414 | 3.408 |
| Average previous GMV | ₹1,972.91 | ₹1,961.78 |
| Average previous discount | ₹40.53 | ₹40.24 |
| Average previous delivery fees | ₹51.21 | ₹51.11 |

No statistically significant differences were detected in these baseline metrics using the available customer-level summary statistics.

This supports the comparability of the two groups on the measured pre-experiment characteristics.

## 6.3 Before-and-After Customer Changes

| Metric | Control | Free Delivery |
|---|---:|---:|
| Average order change/customer | +0.6573 | +0.7931 |
| Average net GMV change/customer | +₹292.95 | +₹376.25 |
| Experiment delivery fees/customer | ₹67.57 | ₹51.81 |

Free Delivery showed a higher average increase in both delivered orders and net GMV.

# 7. Statistical Significance Testing

Welch's independent two-sample t-test was used to compare customer-level changes between the experiment groups.

| Metric | Difference in favour of Free Delivery | p-value |
|---|---:|---:|
| Order change/customer | +0.1358 | 4.408 × 10⁻⁶ |
| Net GMV change/customer | +₹83.30 | 2.169 × 10⁻⁶ |

Both comparisons were statistically significant at the 5% significance level.

The 95% confidence intervals were:

- Order change: +0.0778 to +0.1937 orders/customer.
- Net GMV change: +₹48.84 to +₹117.77/customer.

These results provide strong evidence of a positive difference in customer-level delivered-order activity and net GMV change.

A separate customer-level comparison of contribution per assigned customer found a statistically significant decline for Free Delivery:

| Metric | Difference (Free Delivery − Control) | p-value | 95% confidence interval |
|---|---:|---:|---:|
| Contribution/customer | −₹14.45 | 3.8996 × 10⁻⁶ | −₹20.58 to −₹8.31 |

This confirms that the increase in delivered-order activity and net GMV did not translate into higher contribution per assigned customer.

# 8. Contribution Margin Analysis

The contribution model incorporates:

- Goods margin after discounts and refunds
- Delivery-fee revenue
- Packaging cost
- Rider cost by hour
- Allocated fixed night-store operating cost

The goods margin assumption is 22%, packaging cost is ₹7 per order, and night-store cost is ₹2,300 per enabled store per night.

## 8.1 Final Results

| Metric | Control | Free Delivery |
|---|---:|---:|
| Contribution before night cost | ₹75,68,990.05 | ₹74,76,398.45 |
| Allocated night cost | ₹9,55,309.47 | ₹11,05,490.53 |
| Contribution after night cost | ₹66,13,680.58 | ₹63,70,907.93 |
| Contribution/customer | ₹316.41 | ₹301.97 |
| Contribution/order | ₹77.72 | ₹71.89 |

The Control group generated approximately ₹2,42,772.65 more total contribution after allocated night-store costs.

Free Delivery generated more orders but lower contribution per assigned customer and per order.

# 9. Key Business Insights

1. Free Delivery is associated with higher customer-level delivered-order activity.
2. Free Delivery is associated with higher customer-level net GMV growth.
3. Delivery-fee revenue per customer is lower in the Free Delivery group.
4. Free Delivery has a higher share of night orders.
5. Higher night-order activity increases its allocated share of fixed night-store costs.
6. The Control group performs better on contribution per customer and per order.

# 10. Business Recommendation

Based on the current analysis, Zippto should avoid implementing unconditional Free Delivery across all Night Owl customers.

Instead, the company should investigate a targeted Free Delivery strategy.

Potential approaches include:

- Offering Free Delivery to selected customer segments.
- Testing minimum order-value requirements.
- Evaluating promotional eligibility by customer purchasing behaviour.
- Monitoring contribution per order alongside GMV and order volume.
- Running further controlled experiments to identify profitable customer segments.

The objective should be to increase customer activity without sacrificing sustainable contribution margin.

# 11. Limitations and Assumptions

1. The cleaned order dataset contains delivered orders, not all placed or cancelled orders.
2. Pre-experiment customer history available for this analysis begins on 3 August 2026.
3. The night-store cost calculation assumes 16 enabled stores, 56 nights and ₹2,300 per store-night.
4. Fixed night-store cost is allocated proportionally across experiment-group orders within each store-night.
5. The contribution model assumes the supplied cost-sheet parameters are applicable throughout the analysis period.
6. The treatment effect should be interpreted in light of the experiment assignment design and the available data.
7. Statistical tests were conducted using customer-level observations. Reported results are rounded for presentation; calculations used full-precision values.
8. Refund treatment and delivery-fee treatment should be validated against the competition's accounting definitions.

# 12. Conclusion

The Free Delivery experiment demonstrates a trade-off between customer activity and contribution profitability.

Although Free Delivery shows statistically significant improvements in delivered-order activity and net GMV change, it does not outperform Control in contribution per customer or contribution per order.

Therefore, the best business direction is not simply to maximise orders. Zippto should focus on profitable customer growth through targeted incentives, improved delivery economics and further experimentation.

**Final takeaway: Growth matters, but sustainable contribution matters more.**


# CFO MEMO — ZIPTTO NIGHT OWL
**To:** Chief Financial Officer, Zippto  
**Subject:** Financial Evaluation of the Night Owl Free Delivery Experiment  
**Period:** 28 September – 22 November 2026

## Executive Decision

**Recommendation: Do not roll out unconditional Free Delivery.** The experiment improved customer activity and net GMV, but reduced contribution profitability.

## Financial Findings

- Free Delivery generated **88,625 delivered orders**, compared with 85,101 in Control.
- Net GMV change per assigned customer was approximately **₹83.30 higher** under Free Delivery.
- Contribution after allocated night-store costs was ₹63.71 lakh for Free Delivery versus ₹66.14 lakh for Control.
- Contribution per assigned customer declined from **₹316.41 to ₹301.97**, a reduction of ₹14.45.
- Contribution per order declined from ₹77.72 to ₹71.89.
- The contribution/customer difference was statistically significant (p = 0.00000390).

## Financial Interpretation

The increase in delivered-order activity did not compensate for lower delivery-fee revenue and higher allocated operating costs. Free Delivery therefore generated incremental activity without improving contribution economics.

## Recommended Actions

1. Avoid a universal Free Delivery rollout.
2. Test targeted promotions for selected customer segments.
3. Evaluate minimum basket-value thresholds.
4. Monitor contribution per order and per assigned customer alongside GMV.
5. Run further controlled experiments before scaling.

## Final CFO Recommendation

Prioritise profitable customer growth over order-volume growth. Any expansion of Free Delivery should be conditional on demonstrating positive incremental contribution after all relevant operating costs.