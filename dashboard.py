import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import numpy as np

# =====================================================
# PAGE SETUP
# =====================================================

st.set_page_config(
    page_title="Baseball Analytics Dashboard",
    layout="wide"
)

st.title("Baseball Pitching Analytics Dashboard")

# =====================================================
# LOAD DATA
# =====================================================

df = pd.read_csv("pitching.csv")

# =====================================================
# CLEAN COLUMNS
# =====================================================

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
)

# =====================================================
# CLEAN BAD VALUES
# =====================================================

df.replace(
    ["#DIV/0!", "-", ""],
    pd.NA,
    inplace=True
)

# =====================================================
# CONVERT NUMBERS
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

    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# =====================================================
# CREATE PERCENTAGES
# =====================================================

counts = ["0-0", "1-1", "2-2", "3-2"]

for count in counts:

    df[f"{count}%"] = (
        df[f"{count} strikes"] /
        df[f"{count} total"]
    )

# =====================================================
# ADVANCED METRICS
# =====================================================

df["danger score"] = (

    df["3-2 total"].fillna(0) * 2 +

    df["2-2 total"].fillna(0)
)

df["command score"] = (

    df["0-0%"].fillna(0) * 0.4 +

    df["1-1%"].fillna(0) * 0.3 +

    df["2-2%"].fillna(0) * 0.2 +

    df["3-2%"].fillna(0) * 0.1
)

# =====================================================
# PITCHER SUMMARY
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
# CREATE PERCENTAGES
# =====================================================

for count in counts:

    pitchers[f"{count}%"] = (

        pitchers[f"{count} strikes"] /

        pitchers[f"{count} total"]
    )

# =====================================================
# SAMPLE SIZE
# =====================================================

pitchers["sample size"] = (

    pitchers["0-0 total"] +

    pitchers["1-1 total"] +

    pitchers["2-2 total"] +

    pitchers["3-2 total"]
)

# =====================================================
# WEIGHTED COMMAND
# =====================================================

pitchers["weighted command"] = (

    pitchers["command score"] *

    np.log1p(pitchers["sample size"])
)

# =====================================================
# FULL COUNTS PER GAME
# =====================================================

pitchers["3-2 per game"] = (

    df.groupby("pitcher")["3-2 total"]

    .mean()
)

# =====================================================
# MINIMUM SAMPLE FILTER
# =====================================================

min_sample = st.sidebar.slider(
    "Minimum Sample Size",
    0,
    100,
    10
)

pitchers = pitchers[
    pitchers["sample size"] >= min_sample
]

# =====================================================
# SORT
# =====================================================

pitchers = pitchers.sort_values(
    "weighted command",
    ascending=False
)

# =====================================================
# TEAM STATS
# =====================================================

st.header("Team Statistics")

col1, col2, col3, col4 = st.columns(4)

for i, count in enumerate(counts):

    strikes = df[f"{count} strikes"].sum()
    total = df[f"{count} total"].sum()

    pct = strikes / total

    if i == 0:
        col1.metric(f"{count}%", f"{pct:.1%}")

    elif i == 1:
        col2.metric(f"{count}%", f"{pct:.1%}")

    elif i == 2:
        col3.metric(f"{count}%", f"{pct:.1%}")

    else:
        col4.metric(f"{count}%", f"{pct:.1%}")

# =====================================================
# PITCHER TABLE
# =====================================================

st.header("Pitcher Rankings")

display = pitchers[[
    "0-0%",
    "1-1%",
    "2-2%",
    "3-2%",
    "3-2 per game",
    "danger score",
    "command score",
    "weighted command",
    "sample size"
]]

st.dataframe(
    display.style.format({

        "0-0%": "{:.1%}",
        "1-1%": "{:.1%}",
        "2-2%": "{:.1%}",
        "3-2%": "{:.1%}",

        "3-2 per game": "{:.2f}",

        "danger score": "{:.2f}",

        "command score": "{:.3f}",

        "weighted command": "{:.3f}"
    }),
    use_container_width=True
)

# =====================================================
# CHARTS
# =====================================================

st.header("Visualizations")

# -----------------------------------------------------
# COMMAND SCORE CHART
# -----------------------------------------------------

fig1, ax1 = plt.subplots(figsize=(10, 6))

pitchers["weighted command"].sort_values().plot(
    kind="barh",
    ax=ax1
)

ax1.set_title("Weighted Command Score")

st.pyplot(fig1)

# -----------------------------------------------------
# FULL COUNTS CHART
# -----------------------------------------------------

fig2, ax2 = plt.subplots(figsize=(10, 6))

pitchers["3-2 per game"].sort_values().plot(
    kind="barh",
    ax=ax2
)

ax2.set_title("3-2 Counts Per Game")

st.pyplot(fig2)

# -----------------------------------------------------
# SCATTER PLOT
# -----------------------------------------------------

st.header("Correlation")

fig3, ax3 = plt.subplots(figsize=(8, 6))

ax3.scatter(
    pitchers["0-0%"],
    pitchers["3-2 per game"]
)

ax3.set_xlabel("0-0 Strike %")

ax3.set_ylabel("3-2 Counts Per Game")

ax3.set_title(
    "First Pitch Strikes vs Full Counts"
)

st.pyplot(fig3)

# =====================================================
# REPORT FILE
# =====================================================

with open("report.txt", "w") as f:

    f.write(
        "=== BASEBALL ANALYTICS REPORT ===\n\n"
    )

    f.write(
        "WEIGHTED COMMAND RANKINGS\n\n"
    )

    for pitcher, row in pitchers.iterrows():

        f.write(f"{pitcher}\n")

        f.write(
            f"Weighted Command: "
            f"{row['weighted command']:.3f}\n"
        )

        f.write(
            f"0-0%: "
            f"{row['0-0%']:.1%}\n"
        )

        f.write(
            f"3-2/Game: "
            f"{row['3-2 per game']:.2f}\n"
        )

        f.write(
            f"Sample Size: "
            f"{row['sample size']:.0f}\n\n"
        )

st.success("Dashboard updated successfully.")