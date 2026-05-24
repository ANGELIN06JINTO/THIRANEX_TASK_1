"""
Sales & Revenue Dashboard
Thiranex Internship - Task 1
Uses: sales_data_sample.csv
Charts:
  1. Monthly Revenue Trend (Line Chart) - 2003 to 2005
  2. Revenue by Product Line (Horizontal Bar Chart)
  3. Deal Size Distribution (Pie Chart)
"""


# ─── 1. LOAD & CLEAN DATA ────────────────────────────────────────────────────

df = pd.read_csv("sales_data_sample.csv", encoding="latin1")

# Parse date column
df["ORDERDATE"] = pd.to_datetime(df["ORDERDATE"], format="%m/%d/%Y %H:%M")

# Keep only Shipped orders for accurate revenue analysis
df_shipped = df[df["STATUS"] == "Shipped"].copy()

# Year-Month column for trend chart
df_shipped["YearMonth"] = df_shipped["ORDERDATE"].dt.to_period("M")

# ─── 2. AGGREGATE DATA ───────────────────────────────────────────────────────

# Chart 1 — Monthly Revenue Trend
monthly = (
    df_shipped.groupby("YearMonth")["SALES"]
    .sum()
    .reset_index()
    .sort_values("YearMonth")
)
monthly["YearMonth_str"] = monthly["YearMonth"].astype(str)
monthly["SALES_K"] = monthly["SALES"] / 1000  # convert to $K

# Chart 2 — Revenue by Product Line
by_product = (
    df_shipped.groupby("PRODUCTLINE")["SALES"]
    .sum()
    .sort_values(ascending=True)  # ascending so biggest is at top in horizontal bar
    .reset_index()
)
by_product["SALES_K"] = by_product["SALES"] / 1000

# Chart 3 — Deal Size Distribution
deal_counts = df_shipped["DEALSIZE"].value_counts()
deal_revenue = df_shipped.groupby("DEALSIZE")["SALES"].sum()

# ─── KPI CALCULATIONS ────────────────────────────────────────────────────────

total_revenue     = df_shipped["SALES"].sum()
total_orders      = df_shipped["ORDERNUMBER"].nunique()
avg_order_value   = df_shipped.groupby("ORDERNUMBER")["SALES"].sum().mean()
best_product_line = by_product.sort_values("SALES", ascending=False).iloc[0]["PRODUCTLINE"]
top_month         = monthly.loc[monthly["SALES"].idxmax(), "YearMonth_str"]

# ─── 3. FIGURE SETUP ─────────────────────────────────────────────────────────

plt.rcParams.update({
    "font.family":      "DejaVu Sans",
    "axes.spines.top":  False,
    "axes.spines.right":False,
    "axes.grid":        True,
    "grid.alpha":       0.25,
    "grid.linestyle":   "--",
    "axes.facecolor":   "#F9F9F7",
    "figure.facecolor": "#FFFFFF",
    "text.color":       "#1A1A18",
    "axes.labelcolor":  "#4A4A47",
    "xtick.color":      "#6B6B68",
    "ytick.color":      "#6B6B68",
    "axes.titlepad":    14,
})

COLORS = {
    "blue":   "#378ADD",
    "teal":   "#1D9E75",
    "amber":  "#E09B2D",
    "coral":  "#D85A30",
    "purple": "#7F77DD",
    "pink":   "#D4537E",
    "green":  "#639922",
    "gray":   "#888780",
}

BAR_PALETTE = [
    COLORS["blue"], COLORS["teal"], COLORS["amber"],
    COLORS["coral"], COLORS["purple"], COLORS["pink"], COLORS["green"]
]

PIE_PALETTE = [COLORS["teal"], COLORS["blue"], COLORS["amber"]]

fig = plt.figure(figsize=(16, 12), facecolor="#FFFFFF")
fig.subplots_adjust(top=0.88, bottom=0.08, left=0.07, right=0.97, hspace=0.45, wspace=0.35)

# ─── TITLE BANNER ────────────────────────────────────────────────────────────

fig.text(
    0.5, 0.95, "Sales & Revenue Dashboard",
    ha="center", va="top",
    fontsize=22, fontweight="bold", color="#1A1A18"
)
fig.text(
    0.5, 0.915,
    f"2003 – 2005  |  Shipped Orders Only  |  "
    f"Total Revenue: ${total_revenue:,.0f}  |  "
    f"Orders: {total_orders:,}  |  "
    f"Avg Order Value: ${avg_order_value:,.0f}  |  "
    f"Top Line: {best_product_line}",
    ha="center", va="top",
    fontsize=10, color="#6B6B68"
)

# Thin separator line under banner
fig.add_artist(
    plt.Line2D([0.05, 0.95], [0.895, 0.895],
               transform=fig.transFigure,
               color="#DDDDDA", linewidth=1)
)

# ─── GRID LAYOUT ─────────────────────────────────────────────────────────────

gs = GridSpec(2, 2, figure=fig,
              top=0.87, bottom=0.08,
              left=0.07, right=0.97,
              hspace=0.45, wspace=0.35)

ax1 = fig.add_subplot(gs[0, :])     # Chart 1 — full width top row
ax2 = fig.add_subplot(gs[1, 0])     # Chart 2 — bottom left
ax3 = fig.add_subplot(gs[1, 1])     # Chart 3 — bottom right

# ════════════════════════════════════════════════════════════════════════════
# CHART 1 — Monthly Revenue Trend (Line Chart)
# ════════════════════════════════════════════════════════════════════════════

x_vals = range(len(monthly))
y_vals = monthly["SALES_K"].values

ax1.fill_between(x_vals, y_vals, alpha=0.12, color=COLORS["blue"])
ax1.plot(x_vals, y_vals,
         color=COLORS["blue"], linewidth=2.2,
         marker="o", markersize=4.5,
         markerfacecolor="white", markeredgewidth=1.8,
         markeredgecolor=COLORS["blue"], zorder=5)

# Highlight peak month
peak_idx = monthly["SALES"].idxmax()
ax1.scatter(
    peak_idx, y_vals[peak_idx],
    color=COLORS["coral"], s=80, zorder=6
)
ax1.annotate(
    f"Peak  ${y_vals[peak_idx]:.1f}K\n{top_month}",
    xy=(peak_idx, y_vals[peak_idx]),
    xytext=(peak_idx + 0.8, y_vals[peak_idx] + 12),
    fontsize=8.5, color=COLORS["coral"],
    arrowprops=dict(arrowstyle="->", color=COLORS["coral"], lw=1.2)
)

# Year separator lines
year_starts = monthly[monthly["YearMonth_str"].str.endswith("-01")].index.tolist()
for idx in year_starts:
    if idx > 0:
        ax1.axvline(idx, color="#CCCCCA", linewidth=1, linestyle="--", alpha=0.6)
        year_label = monthly.loc[idx, "YearMonth_str"][:4]
        ax1.text(idx + 0.3, ax1.get_ylim()[0] if ax1.get_ylim()[0] != 0 else 5,
                 year_label, fontsize=8, color="#9A9994")

# X-axis: show every 3rd label to avoid crowding
step = max(1, len(monthly) // 10)
ax1.set_xticks(range(0, len(monthly), step))
ax1.set_xticklabels(
    [monthly["YearMonth_str"].iloc[i] for i in range(0, len(monthly), step)],
    rotation=35, ha="right", fontsize=8.5
)
ax1.set_ylabel("Revenue ($K)", fontsize=10)
ax1.set_title("Monthly Revenue Trend", fontsize=13, fontweight="bold", loc="left")
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}K"))

# ════════════════════════════════════════════════════════════════════════════
# CHART 2 — Revenue by Product Line (Horizontal Bar)
# ════════════════════════════════════════════════════════════════════════════

bars = ax2.barh(
    by_product["PRODUCTLINE"],
    by_product["SALES_K"],
    color=BAR_PALETTE[:len(by_product)],
    edgecolor="none",
    height=0.6
)

# Value labels on each bar
for bar, val in zip(bars, by_product["SALES_K"]):
    ax2.text(
        bar.get_width() + 5,
        bar.get_y() + bar.get_height() / 2,
        f"${val:,.0f}K",
        va="center", fontsize=8.5, color="#4A4A47"
    )

ax2.set_xlabel("Revenue ($K)", fontsize=10)
ax2.set_title("Revenue by Product Line", fontsize=13, fontweight="bold", loc="left")
ax2.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"${v:,.0f}K"))
ax2.set_xlim(0, by_product["SALES_K"].max() * 1.22)
ax2.grid(axis="y", alpha=0)  # no horizontal gridlines for bar chart

# ════════════════════════════════════════════════════════════════════════════
# CHART 3 — Deal Size Distribution (Pie / Donut)
# ════════════════════════════════════════════════════════════════════════════

sizes      = deal_revenue.values
labels_raw = deal_revenue.index.tolist()
total_rev  = deal_revenue.sum()

wedges, texts, autotexts = ax3.pie(
    sizes,
    labels=None,
    autopct="%1.1f%%",
    colors=PIE_PALETTE[:len(sizes)],
    startangle=140,
    wedgeprops=dict(width=0.55, edgecolor="white", linewidth=2),   # donut
    pctdistance=0.78,
    textprops={"fontsize": 9.5, "color": "white", "fontweight": "bold"}
)

# Centre label
ax3.text(0, 0, f"${total_rev/1e6:.1f}M\nTotal",
         ha="center", va="center",
         fontsize=11, fontweight="bold", color="#1A1A18")

# Custom legend with count + revenue
legend_labels = [
    f"{lbl}  |  {deal_counts[lbl]:,} orders  |  ${deal_revenue[lbl]/1e3:,.0f}K"
    for lbl in labels_raw
]
legend_patches = [
    mpatches.Patch(color=PIE_PALETTE[i], label=legend_labels[i])
    for i in range(len(labels_raw))
]
ax3.legend(
    handles=legend_patches,
    loc="lower center",
    bbox_to_anchor=(0.5, -0.22),
    fontsize=8.5,
    frameon=False,
    ncol=1
)
ax3.set_title("Deal Size Distribution", fontsize=13, fontweight="bold", loc="left",
              x=-0.05)

# ─── SAVE ─────────────────────────────────────────────────────────────────────

output_path = "sales_dashboard.png"
plt.savefig(output_path, dpi=160, bbox_inches="tight", facecolor="#FFFFFF")
plt.show()
plt.close()
print(f"Dashboard saved to: {output_path}")

# ─── PRINT KPI SUMMARY ────────────────────────────────────────────────────────

print("\n" + "="*50)
print("         KPI SUMMARY")
print("="*50)
print(f"  Total Revenue     :  ${total_revenue:>12,.2f}")
print(f"  Total Orders      :  {total_orders:>12,}")
print(f"  Avg Order Value   :  ${avg_order_value:>12,.2f}")
print(f"  Best Product Line :  {best_product_line}")
print(f"  Peak Month        :  {top_month}")
print("="*50)
