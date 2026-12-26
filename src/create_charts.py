
import matplotlib.pyplot as plt
from pathlib import Path

# Project folders
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHART_DIR = PROJECT_ROOT / "reports" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)


def create_bar_chart(title, labels, values, ylabel, filename):
    plt.figure(figsize=(9, 5))

    bars = plt.bar(labels, values)

    plt.title(title, fontsize=15, fontweight="bold")
    plt.ylabel(ylabel, fontsize=11)
    plt.grid(axis="y", alpha=0.3)

    for bar, value in zip(bars, values):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:,.2f}" if isinstance(value, float) else f"{value:,}",
            ha="center",
            va="bottom",
            fontsize=10
        )

    plt.tight_layout()
    plt.savefig(CHART_DIR / filename, dpi=300)
    plt.close()

    print(f"Created: {filename}")


# Chart 1: Day vs Night order volume
create_bar_chart(
    title="Zippto Order Volume: Day vs Night",
    labels=["Day", "Night"],
    values=[287638, 29343],
    ylabel="Number of Delivered Orders",
    filename="01_day_vs_night_orders.png"
)

# Chart 2: Delivery time comparison
create_bar_chart(
    title="Average Delivery Time: Day vs Night",
    labels=["Day", "Night"],
    values=[9.12, 12.51],
    ylabel="Average Delivery Time (Minutes)",
    filename="02_delivery_time_comparison.png"
)

# Chart 3: Average order change per customer
create_bar_chart(
    title="Experiment Impact: Order Change per Customer",
    labels=["Control", "Free Delivery"],
    values=[0.6573, 0.7931],
    ylabel="Average Change in Delivered Orders",
    filename="03_experiment_order_growth.png"
)

# Chart 4: Contribution per customer
create_bar_chart(
    title="Contribution per Assigned Customer",
    labels=["Control", "Free Delivery"],
    values=[316.41, 301.97],
    ylabel="Contribution (INR)",
    filename="04_contribution_comparison.png"
)

print("\nAll charts generated successfully!")
print(f"Charts saved in: {CHART_DIR}")
