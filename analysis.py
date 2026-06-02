import pandas as pd
import matplotlib.pyplot as plt

# =====================================================
# LOAD CSV
# =====================================================

df = pd.read_csv("pitching.csv")

# =====================================================
# CLEAN COLUMN NAMES
# =====================================================

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
)

# =====================================================
# REPLACE BAD VALUES
# =====================================================

df.replace(
    ["#DIV/0!", "-", ""],
    pd.NA,
    inplace=True
)

# =====================================================
# PRINT COLUMNS
# =====================================================

print("\nColumns Found:")
print(df.columns.tolist())

# =====================================================
# CONVERT TO NUMBERS
# =====================================================

numeric_cols = [

    "0-0 strikes",
    "0-0 total",

    "1-1 strikes",
    "1-1 total",

    "2-2 strikes",
    "2-2 total",

    "3-2 strikes",
    "3-2 total"
]

for col in numeric_cols:

    if col in df.columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

# =====================================================
# CREATE PERCENTAGES
# =====================================================

counts = ["0-0", "1-1", "2-2", "3-2"]

for count in counts:

    strikes = f"{count} strikes"
    total = f"{count} total"

    df[f"{count}%"] = (
        df[strikes] / df[total]
    )

# =====================================================
# AHEAD ANALYSIS
# =====================================================

df["ahead"] = df["0-0%"] >= 0.60

ahead_stats = (

    df.groupby("ahead")["3-2 total"]

    .mean()
)

# =====================================================
# DANGER SCORE
# =====================================================

df["danger score"] = (

    df["3-2 total"].fillna(0) * 2 +

    df["2-2 total"].fillna(0)
)

# =====================================================
# COMMAND SCORE
# =====================================================

df["command score"] = (

    df["0-0%"].fillna(0) * 0.4 +

    df["1-1%"].fillna(0) * 0.3 +

    df["2-2%"].fillna(0) * 0.2 +

    df["3-2%"].fillna(0) * 0.1
)

# =====================================================
# PITCHER TOTALS
# =====================================================

pitchers = df.groupby("pitcher").agg({

    "0-0 strikes": "sum",
    "0-0 total": "sum",

    "1-1 strikes": "sum",
    "1-1 total": "sum",

    "2-2 strikes": "sum",
    "2-2 total": "sum",

    "3-2 strikes": "sum",
    "3-2 total": "sum",

    "danger score": "mean",
    "command score": "mean"
})

# =====================================================
# PITCHER PERCENTAGES
# =====================================================

for count in counts:

    pitchers[f"{count}%"] = (

        pitchers[f"{count} strikes"] /

        pitchers[f"{count} total"]
    )

# =====================================================
# FULL COUNTS PER GAME
# =====================================================

pitchers["3-2 per game"] = (

    df.groupby("pitcher")["3-2 total"]

    .mean()
)

# =====================================================
# SORT PITCHERS
# =====================================================

pitchers = pitchers.sort_values(
    "command score",
    ascending=False
)

# =====================================================
# CORRELATION
# =====================================================

correlation = df[[
    "0-0%",
    "1-1%",
    "2-2%",
    "3-2%"
]].corr()

# =====================================================
# WRITE REPORT
# =====================================================

with open("report.txt", "w") as f:

    # =================================================
    # TEAM SUMMARY
    # =================================================

    f.write("=====================================\n")

    f.write("BELLAIRE BASEBALL ANALYTICS REPORT\n")

    f.write("=====================================\n\n")

    f.write("=== TEAM COMMAND ===\n\n")

    for count in counts:

        strikes = df[f"{count} strikes"].sum()
        total = df[f"{count} total"].sum()

        if total > 0:

            pct = strikes / total

            f.write(
                f"{count} Strike Rate: "
                f"{pct:.1%}\n"
            )

    f.write("\n")

    # =================================================
    # COUNT IMPACT
    # =================================================

    f.write("=== COUNT IMPACT ===\n\n")

    if True in ahead_stats.index and False in ahead_stats.index:

        diff = (
            ahead_stats[False] -
            ahead_stats[True]
        )

        f.write(
            f"Pitchers ahead early average "
            f"{diff:.2f} fewer full counts "
            f"per game.\n\n"
        )

    # =================================================
    # PITCHER PERFORMANCE
    # =================================================

    f.write("=== PITCHER PERFORMANCE ===\n\n")

    for pitcher, row in pitchers.iterrows():

        f.write(f"{pitcher}\n")

        f.write(
            f"  0-0 Strike %: "
            f"{row['0-0%']:.1%}\n"
        )

        f.write(
            f"  1-1 Strike %: "
            f"{row['1-1%']:.1%}\n"
        )

        f.write(
            f"  2-2 Strike %: "
            f"{row['2-2%']:.1%}\n"
        )

        f.write(
            f"  3-2 Strike %: "
            f"{row['3-2%']:.1%}\n"
        )

        f.write(
            f"  3-2 Counts/Game: "
            f"{row['3-2 per game']:.2f}\n"
        )

        f.write(
            f"  Danger Score: "
            f"{row['danger score']:.2f}\n"
        )

        f.write(
            f"  Command Score: "
            f"{row['command score']:.3f}\n\n"
        )

    # =================================================
    # CORRELATION
    # =================================================

    f.write("=== COUNT CORRELATION ===\n\n")

    f.write(str(correlation))

    f.write("\n\n")

    # =================================================
    # INSIGHTS
    # =================================================

    f.write("=== BASEBALL INSIGHTS ===\n\n")

    insights = [

        "Getting ahead early reduces stressful counts.",

        "Pitchers with strong first-pitch strike "
        "rates avoid full counts more consistently.",

        "Deep counts increase pressure on pitchers.",

        "Consistent command matters more than "
        "occasional dominance."
    ]

    for insight in insights:

        f.write(f"- {insight}\n")

# =====================================================
# VISUALIZATIONS
# =====================================================

# -----------------------------------------------------
# FIRST PITCH STRIKE %
# -----------------------------------------------------

pitchers["0-0%"].sort_values().plot(
    kind="barh",
    figsize=(10, 6)
)

plt.title("First Pitch Strike Percentage")

plt.xlabel("Strike Rate")

plt.tight_layout()

plt.savefig("first_pitch_strike_rate.png")

plt.close()

# -----------------------------------------------------
# FULL COUNTS PER GAME
# -----------------------------------------------------

pitchers["3-2 per game"].sort_values().plot(
    kind="barh",
    figsize=(10, 6)
)

plt.title("3-2 Counts Per Game")

plt.xlabel("Average Full Counts")

plt.tight_layout()

plt.savefig("full_counts.png")

plt.close()

# -----------------------------------------------------
# COMMAND SCORE
# -----------------------------------------------------

pitchers["command score"].sort_values().plot(
    kind="barh",
    figsize=(10, 6)
)

plt.title("Command Score")

plt.xlabel("Command Score")

plt.tight_layout()

plt.savefig("command_score.png")

plt.close()

# =====================================================
# DONE
# =====================================================

print("\nAnalysis complete.")

print("\nGenerated Files:")

files = [
    "report.txt",
    "first_pitch_strike_rate.png",
    "full_counts.png",
    "command_score.png"
]

for file in files:

    print(f"- {file}")