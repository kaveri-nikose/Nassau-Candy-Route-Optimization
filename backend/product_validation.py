import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "dataset" / "nassau_candy.csv")

print("\n========== UNIQUE PRODUCT COUNT ==========")
print(df["Product Name"].nunique())

print("\n========== PRODUCT-WISE RECORD DISTRIBUTION ==========")
result = (
    df.groupby(["Division", "Product Name"])
    .agg(
        Total_Records=("Order ID", "count"),
        Unique_Orders=("Order ID", "nunique"),
        Total_Units=("Units", "sum"),
        Total_Sales=("Sales", "sum")
    )
    .sort_values("Total_Records", ascending=False)
)

print(result.to_string())

print("\n========== PRODUCT VALIDATION COMPLETED ==========")
