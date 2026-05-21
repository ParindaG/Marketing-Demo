import numpy as np
import pandas as pd
from pathlib import Path


def generate_marketing_data(num_rows: int = 500, seed: int = 42) -> pd.DataFrame:
    """Generate a realistic marketing campaign dataset with intentional poor performers."""
    np.random.seed(seed)

    platforms = ["Meta", "Google", "LinkedIn"]
    audience_segments = [
        "Tech Bros 25-34",
        "Soccer Moms",
        "Entrepreneur Founders",
        "Fitness Junkies",
        "Luxury Shoppers",
        "Sustainability Advocates",
        "College Students",
        "Retiree Explorers",
        "Urban Professionals",
        "Small Business Owners",
    ]
    creatives = [
        "Performance Boost",
        "Trust Builder",
        "Growth Catalyst",
        "Premium Launch",
        "Community Driven",
        "Value Focused",
        "Digital Edge",
        "Lifestyle Upgrade",
    ]

    data = []
    for i in range(num_rows):
        campaign_id = f"CMP-{1000 + i}"
        platform = np.random.choice(platforms, p=[0.45, 0.4, 0.15])
        segment = np.random.choice(audience_segments)
        creative = np.random.choice(creatives)

        if segment == "Tech Bros 25-34":
            spend = np.random.uniform(1800, 3200)
            impressions = np.random.randint(200000, 350000)
            clicks = np.random.randint(800, 1800)
            conversions = np.random.randint(8, 20)
        elif segment == "Soccer Moms":
            spend = np.random.uniform(1300, 2500)
            impressions = np.random.randint(160000, 280000)
            clicks = np.random.randint(500, 1200)
            conversions = np.random.randint(8, 22)
        elif segment == "Retiree Explorers":
            spend = np.random.uniform(900, 1700)
            impressions = np.random.randint(110000, 180000)
            clicks = np.random.randint(350, 850)
            conversions = np.random.randint(4, 12)
        else:
            spend = np.random.uniform(400, 2200)
            impressions = np.random.randint(40000, 240000)
            clicks = np.random.randint(200, 2400)
            conversions = np.random.randint(10, 120)

        ctr = max(0.0, clicks / impressions)
        cpa = spend / max(conversions, 1)
        roas = np.random.uniform(1.2, 4.5) if conversions > 0 else 0.0

        data.append(
            {
                "Campaign ID": campaign_id,
                "Platform": platform,
                "Audience Segment": segment,
                "Ad Creative Name": creative,
                "Spend ($)": round(spend, 2),
                "Impressions": impressions,
                "Clicks": clicks,
                "Conversions": conversions,
                "CTR": round(ctr * 100, 2),
                "CPA": round(cpa, 2),
                "ROAS": round(roas, 2),
            }
        )

    df = pd.DataFrame(data)

    # Add a few extreme outliers for demonstration
    outlier_rows = df.sample(5, random_state=seed)
    df.loc[outlier_rows.index, "CPA"] = df.loc[outlier_rows.index, "CPA"] * np.random.uniform(2.5, 4.5, size=5)
    df.loc[outlier_rows.index, "CTR"] = df.loc[outlier_rows.index, "CTR"] * np.random.uniform(0.25, 0.45, size=5)

    return df


def export_to_excel(df: pd.DataFrame, path: str | Path = "data/marketing_data.xlsx") -> None:
    """Export the generated marketing dataset to an Excel file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(path, index=False)
    print(f"Marketing data exported to {path.resolve()}")


if __name__ == "__main__":
    df = generate_marketing_data(500)
    export_to_excel(df)
