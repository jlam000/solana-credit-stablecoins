"""
Step 5 (Paper #7): Generate 4 publication-grade 300-DPI figures for
Solana On-Chain Credit, Kinked Interest Rates, and Multi-Issuer Stablecoin Transmission.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TAB_DIR = DATA_DIR / "tables"
FIG_DIR = ROOT / "figures"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial"],
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.22,
    "grid.linestyle": "--",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "font.size": 9.5,
})


def make_fig1(df: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.8), sharex=True, gridspec_kw={"height_ratios": [1.15, 1.0]})
    dates = pd.to_datetime(df["date"])

    # Panel A: Gross Deposits, Total Borrowed ($B) + Utilization (%)
    ax1.fill_between(dates, 0, df["tot_gross_dep"] / 1e9, color="#cbd5e1", alpha=0.55, label="Total Gross Deposits ($B)")
    ax1.plot(dates, df["tot_gross_dep"] / 1e9, color="#475569", lw=1.2)
    ax1.fill_between(dates, 0, df["tot_borrowed"] / 1e9, color="#2563eb", alpha=0.25)
    ax1.plot(dates, df["tot_borrowed"] / 1e9, color="#1d4ed8", lw=1.7, label="Total Borrowed Debt ($B)")
    ax1.set_ylabel("USD Billions ($B)", fontweight="bold")
    ax1.set_ylim(0, max(df["tot_gross_dep"].max() / 1e9 * 1.15, 7.5))

    ax1b = ax1.twinx()
    ax1b.spines["top"].set_visible(False)
    ax1b.grid(False)
    ax1b.plot(dates, df["tot_util_pct"], color="#dc2626", lw=1.25, ls="--", alpha=0.88, label="System Utilization (%)")
    ax1b.axhline(45.0, color="#991b1b", lw=0.8, ls=":", alpha=0.6)
    ax1b.set_ylabel("Utilization (%)", color="#dc2626", fontweight="bold")
    ax1b.tick_params(axis="y", colors="#dc2626")
    ax1b.set_ylim(0, 62)

    # Era dividers
    for dt_str, lbl in [("2024-07-01", "E2: Boom"), ("2025-07-01", "E3: Jup Entry"), ("2026-04-01", "E4: Maturity")]:
        dt = pd.to_datetime(dt_str)
        ax1.axvline(dt, color="#334155", ls=":", lw=1.0, alpha=0.65)
        ax2.axvline(dt, color="#334155", ls=":", lw=1.0, alpha=0.65)
        ax1.text(dt + pd.Timedelta(days=6), ax1.get_ylim()[1] * 0.92, lbl, fontsize=8, color="#334155", fontweight="bold")

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1b.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=True, framealpha=0.92, fontsize=8.3)
    ax1.set_title("A. Solana Lending Gross Deposits, Borrowed Debt, and Utilization Ratio", loc="left", fontweight="bold", fontsize=10.5)

    # Panel B: Borrowed Market Share (%) Stacked Area
    kam_s = df["kamino_bor_share_pct"].fillna(0.0)
    jup_s = df["jup_bor_share_pct"].fillna(0.0)
    sol_s = df["solend_bor_share_pct"].fillna(0.0)
    mfi_s = (100.0 - kam_s - jup_s - sol_s).clip(lower=0.0)

    ax2.stackplot(
        dates,
        kam_s, jup_s, sol_s, mfi_s,
        labels=["Kamino Lend", "Jupiter Lend", "Save (Solend)", "Marginfi"],
        colors=["#1d4ed8", "#0d9488", "#f59e0b", "#64748b"],
        alpha=0.82,
    )
    ax2.set_ylabel("Share of Borrowed Debt (%)", fontweight="bold")
    ax2.set_ylim(0, 100)
    ax2.legend(loc="lower left", ncol=4, frameon=True, framealpha=0.94, fontsize=8.5)
    ax2.set_title("B. Duopoly Disruption: Share of Total Solana Protocol Debt", loc="left", fontweight="bold", fontsize=10.5)
    ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_credit_market_disruption.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig2(df: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 6.6), sharex=True, gridspec_kw={"height_ratios": [1.15, 0.95]})
    dates = pd.to_datetime(df["date"])

    usdc = df["sc_USDC"].fillna(0.0) / 1e9
    usdt = df["sc_USDT"].fillna(0.0) / 1e9
    pyusd = df["sc_PYUSD"].fillna(0.0) / 1e9
    usdgo = df["sc_USDGO"].fillna(0.0) / 1e9
    sofid = df["sc_SOFID"].fillna(0.0) / 1e9
    usd1_usdg_other = (df["sc_total_usd"].fillna(0.0) / 1e9 - (usdc + usdt + pyusd + usdgo + sofid)).clip(lower=0.0)

    ax1.stackplot(
        dates,
        usdc, usdt, pyusd, usdgo, sofid, usd1_usdg_other,
        labels=["USDC", "USDT", "PYUSD", "USDGO", "SOFID", "Other (USD1/USDG/USDe/CASH/M)"],
        colors=["#2563eb", "#16a34a", "#7c3aed", "#ea580c", "#db2777", "#64748b"],
        alpha=0.82,
    )
    ax1.plot(dates, df["sc_total_usd"] / 1e9, color="#0f172a", lw=1.3, label="Total Solana Stablecoins")
    ax1.set_ylabel("Circulation ($B)", fontweight="bold")
    ax1.set_ylim(0, df["sc_total_usd"].max() / 1e9 * 1.15)
    ax1.legend(loc="upper left", ncol=2, frameon=True, framealpha=0.92, fontsize=8.0)
    ax1.set_title("A. Multi-Issuer Expansion of Solana Stablecoin Supply (USD 1.50B to 12.85B+)", loc="left", fontweight="bold", fontsize=10.5)

    # Panel B: Duopoly Share & HHI
    ax2.plot(dates, df["sc_duopoly_share_pct"], color="#1d4ed8", lw=1.7, label="USDC + USDT Duopoly Share (% Left)")
    ax2.set_ylabel("Duopoly Share (%)", color="#1d4ed8", fontweight="bold")
    ax2.tick_params(axis="y", colors="#1d4ed8")
    ax2.set_ylim(45, 103)

    ax2b = ax2.twinx()
    ax2b.spines["top"].set_visible(False)
    ax2b.grid(False)
    ax2b.plot(dates, df["sc_hhi"], color="#dc2626", lw=1.5, ls="--", label="Issuer HHI (Right Axis)")
    ax2b.set_ylabel("Herfindahl Index (HHI)", color="#dc2626", fontweight="bold")
    ax2b.tick_params(axis="y", colors="#dc2626")
    ax2b.set_ylim(2000, 7500)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2b.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="lower left", frameon=True, framealpha=0.92, fontsize=8.5)
    ax2.set_title("B. Issuer De-Concentration: Duopoly Share & Herfindahl Index", loc="left", fontweight="bold", fontsize=10.5)
    ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=4))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_stablecoin_deconcentration.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig3(df: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.7))
    dates = pd.to_datetime(df["date"])

    # Panel A: 30d Moving Average USDC Supply APYs vs 3M T-Bill
    kam_ma = df["apy_kamino_usdc"].rolling(30, min_periods=7).mean()
    save_ma = df["apy_save_usdc"].rolling(30, min_periods=7).mean()
    jup_ma = df["apy_jup_usdc"].rolling(14, min_periods=5).mean()

    ax1.plot(dates, df["apy_kamino_usdc"], color="#93c5fd", lw=0.6, alpha=0.45)
    ax1.plot(dates, kam_ma, color="#1d4ed8", lw=1.8, label="Kamino USDC APY (30d MA)")
    ax1.plot(dates, save_ma, color="#d97706", lw=1.5, ls="-.", label="Save/Solend USDC APY (30d MA)")
    ax1.plot(dates, jup_ma, color="#0d9488", lw=1.8, label="Jupiter Lend USDC APY (14d MA)")
    ax1.plot(dates, df["tbill_3m_pct"], color="#0f172a", lw=1.7, ls="--", label="U.S. 3M T-Bill Rate (^IRX)")
    ax1.set_ylabel("Annualized Yield (%)", fontweight="bold")
    ax1.set_ylim(0, min(float(kam_ma.max()) * 1.45, 22))
    ax1.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=8.0)
    ax1.set_title("A. On-Chain USDC APYs vs. 3-Month T-Bill", loc="left", fontweight="bold", fontsize=10.2)
    ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))

    # Panel B: Kamino USDC Excess Spread vs Utilization + Kink at 45%
    sub = df.dropna(subset=["kamino_util_pct", "usdc_tbill_spread_kam", "jup_bor_share_pct"]).copy()
    sub = sub[sub["kamino_util_pct"] >= 25.0].copy()
    sub["spread_clip"] = sub["usdc_tbill_spread_kam"].clip(-5, 20)
    pre_jup = sub[sub["jup_bor_share_pct"] < 1.0]
    post_jup = sub[sub["jup_bor_share_pct"] >= 1.0]

    ax2.scatter(pre_jup["kamino_util_pct"], pre_jup["spread_clip"], color="#2563eb", s=14, alpha=0.35, label="Pre-Jupiter Lend Era")
    ax2.scatter(post_jup["kamino_util_pct"], post_jup["spread_clip"], color="#0d9488", s=16, alpha=0.48, label="Post-Jupiter Competition")
    ax2.axhline(0.0, color="#0f172a", lw=0.9, ls=":")
    ax2.axvline(45.0, color="#dc2626", lw=1.2, ls="--", label="45% Utilization Kink")

    # Piecewise kink curve controlling for jup_bor_share_pct at sample mean (from Table 3)
    x_grid = np.linspace(28.0, 48.5, 120)
    kink = np.maximum(x_grid - 45.0, 0.0)
    jup_mean = float(sub["jup_bor_share_pct"].mean())
    X_fit = np.column_stack([
        np.ones(len(sub)),
        sub["kamino_util_pct"].values,
        np.maximum(sub["kamino_util_pct"].values - 45.0, 0.0),
        sub["jup_bor_share_pct"].values,
    ])
    beta, *_ = np.linalg.lstsq(X_fit, sub["usdc_tbill_spread_kam"].values, rcond=None)
    # Plot curve for Pre-Jup (jup_share=0) vs Post-Jup (jup_share=40%)
    ax2.plot(x_grid, beta[0] + beta[1] * x_grid + beta[2] * kink + beta[3] * 0.0, color="#1d4ed8", lw=2.0, label="Kink Fit (Pre-Jup Share=0%)")
    ax2.plot(x_grid, beta[0] + beta[1] * x_grid + beta[2] * kink + beta[3] * 40.0, color="#dc2626", lw=2.0, label="Kink Fit (Competition Share=40%)")

    ax2.set_xlabel("Kamino Protocol Utilization (%)", fontweight="bold")
    ax2.set_ylabel("Kamino USDC APY minus 3M T-Bill (pp)", fontweight="bold")
    ax2.set_xlim(27.5, 49.0)
    ax2.set_ylim(-5.5, 18.5)
    ax2.legend(loc="upper right", frameon=True, framealpha=0.92, fontsize=7.6)
    ax2.set_title("B. Utilization Kink (+1.08pp >45%) & Spread Compression", loc="left", fontweight="bold", fontsize=10.2)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_rates_kink_tbill_spread.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig4(df: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.7))

    # Panel A: Snapshot-aligned (SOL_{t-1}) Borrowing & Deposit Response
    sub = df.copy()
    sub["sol_ret_lag1"] = sub["sol_ret_pct"].shift(1)
    sub = sub.dropna(subset=["sol_ret_lag1", "dlog_tot_bor", "dlog_tot_dep"]).copy()
    sub["bor_w"] = sub["dlog_tot_bor"].clip(sub["dlog_tot_bor"].quantile(0.02), sub["dlog_tot_bor"].quantile(0.98))
    sub["dep_w"] = sub["dlog_tot_dep"].clip(sub["dlog_tot_dep"].quantile(0.02), sub["dlog_tot_dep"].quantile(0.98))

    # Decile bins of SOL_{t-1}
    sub["bin"] = pd.qcut(sub["sol_ret_lag1"], q=14, duplicates="drop")
    binned = sub.groupby("bin", observed=True)[["sol_ret_lag1", "dlog_tot_bor", "dlog_tot_dep"]].mean()

    ax1.scatter(binned["sol_ret_lag1"], binned["dlog_tot_bor"], color="#1d4ed8", s=42, zorder=4, label="Total Borrowed Growth (Binned Mean)")
    ax1.scatter(binned["sol_ret_lag1"], binned["dlog_tot_dep"], color="#0d9488", marker="s", s=40, zorder=4, label="Gross Deposit Growth (Binned Mean)")

    # Asymmetric piecewise lines from Table 4b OLS (full sample slopes for reference)
    x_neg = np.linspace(-15, 0, 40)
    x_pos = np.linspace(0, 15, 40)
    # Fit direct binned regression on non-winsorized sub to visualize clean slopes
    for ycol, col, lbl in [("dlog_tot_bor", "#1d4ed8", "Debt Slope: Down +0.61 vs Up +0.47"),
                           ("dlog_tot_dep", "#0d9488", "Dep Slope: Down +0.65 vs Up +0.76")]:
        x_d = np.minimum(sub["sol_ret_lag1"].values, 0.0)
        x_u = np.maximum(sub["sol_ret_lag1"].values, 0.0)
        X = np.column_stack([np.ones(len(sub)), x_d, x_u])
        b, *_ = np.linalg.lstsq(X, sub[ycol].values, rcond=None)
        ax1.plot(x_neg, b[0] + b[1] * x_neg, color=col, lw=2.0, label=lbl)
        ax1.plot(x_pos, b[0] + b[2] * x_pos, color=col, lw=2.0, ls="--")

    ax1.axhline(0.0, color="#64748b", lw=0.8, ls=":")
    ax1.axvline(0.0, color="#64748b", lw=0.8, ls=":")
    ax1.set_xlabel("Prior-Day SOL Return (%)", fontweight="bold")
    ax1.set_ylabel("Next-Snapshot Daily Growth (%)", fontweight="bold")
    ax1.set_xlim(-14, 14)
    ax1.set_ylim(-9, 10.5)
    ax1.legend(loc="upper left", frameon=True, framealpha=0.92, fontsize=7.6)
    ax1.set_title("A. Snapshot-Aligned Asymmetric Leverage Slopes", loc="left", fontweight="bold", fontsize=10.2)

    # Panel B: Regime Bar Comparison (Crash <= -5%, Normal, Rally >= +5%) from Table 4
    cells = pd.read_csv(TAB_DIR / "table4_crash_cells.csv")
    order = ["Crash Days (SOL <= -5%)", "Normal Days (|SOL| < 5%)", "Rally Days (SOL >= +5%)"]
    cells["order"] = cells["regime"].map({r: i for i, r in enumerate(order)})
    cells = cells.sort_values("order")

    x = np.arange(len(cells))
    w = 0.25
    ax2.bar(x - w, cells["med_dlog_borrowed_w"], width=w, color="#1d4ed8", alpha=0.88, label="Median Debt Growth (%)")
    ax2.bar(x, cells["mean_dlog_deposits_w"], width=w, color="#64748b", alpha=0.85, label="Mean Deposit Growth (%)")
    ax2.bar(x + w, cells["mean_dlog_sc_w"], width=w, color="#16a34a", alpha=0.88, label="Mean Stablecoin Supply Growth (%)")

    for i, row in enumerate(cells.itertuples()):
        ax2.text(i - w, row.med_dlog_borrowed_w + (0.04 if row.med_dlog_borrowed_w >= 0 else -0.09),
                 f"{row.med_dlog_borrowed_w:+.2f}%", ha="center", fontsize=7.8, fontweight="bold", color="#1e3a8a")
        ax2.text(i, row.mean_dlog_deposits_w + (0.04 if row.mean_dlog_deposits_w >= 0 else -0.09),
                 f"{row.mean_dlog_deposits_w:+.2f}%", ha="center", fontsize=7.8, color="#334155")
        ax2.text(i + w, row.mean_dlog_sc_w + 0.04,
                 f"{row.mean_dlog_sc_w:+.2f}%", ha="center", fontsize=7.8, fontweight="bold", color="#15803d")

    ax2.axhline(0.0, color="#0f172a", lw=0.9)
    ax2.set_xticks(x)
    ax2.set_xticklabels(["Crash\n(SOL <= -5%\nn=89)", "Normal\n(|SOL| < 5%\nn=895)", "Rally\n(SOL >= +5%\nn=102)"], fontsize=8.8)
    ax2.set_ylabel("Winsorized Daily Log Change (%)", fontweight="bold")
    ax2.set_ylim(-0.85, 0.72)
    ax2.legend(loc="lower left", frameon=True, framealpha=0.92, fontsize=7.8)
    ax2.set_title("B. Stress Regimes: Deleveraging vs. Stablecoin Flight-to-Safety", loc="left", fontweight="bold", fontsize=10.2)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_crash_deleveraging_safety.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig5(df: pd.DataFrame):
    t7 = pd.read_csv(TAB_DIR / "table7_stablecoin_granger_stress.csv")
    cr = t7[(t7["section"] == "Crash_Issuer_Decomposition") & (t7["series"] != "total_usd")].copy()
    cr = cr.sort_values("crash_mean_pct", ascending=True)

    curves = pd.read_csv(DATA_DIR / "credit_loop_curves.csv")
    curves["date"] = pd.to_datetime(curves["date"])

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.7))

    # Panel A: Crash-day stablecoin issuer mint/burn rotation
    ax = axes[0]
    colors = ["#0d9488" if v >= 0 else "#dc2626" for v in cr["crash_mean_pct"]]
    y_pos = np.arange(len(cr))
    ax.barh(y_pos, cr["crash_mean_pct"], color=colors, alpha=0.88, height=0.62)
    ax.axvline(0.0, color="#334155", linewidth=1.0)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{row['series']} (n={int(row['n_crash'])})" for _, row in cr.iterrows()], fontsize=8.8)
    for i, (_, row) in enumerate(cr.iterrows()):
        v = float(row["crash_mean_pct"])
        star = "***" if pd.notna(row["p_val"]) and float(row["p_val"]) < 0.001 else ""
        ha = "left" if v >= 0 else "right"
        pad = 0.03 if v >= 0 else -0.03
        ax.text(v + pad, i, f"{v:+.2f}%{star}", va="center", ha=ha, fontsize=8.3, color="#1e293b", fontweight="bold" if star else "normal")
    ax.set_xlim(-0.82, 1.28)
    ax.set_xlabel("Mean Daily Supply Growth on SOL <= -5% Days (%)")
    ax.set_title("A. Crash-Day Safe-Haven Rotation by Issuer", fontweight="bold", loc="left")

    # Panel B: 1,130-day Kink-Aware Credit Loop Equity Curves
    ax = axes[1]
    series_cfg = [
        ("Credit 9.5% Asset + 2x Kamino Kink Loop", "Credit 9.5% + 2x Loop (9.41% CAGR)", "#0d9488", "-", 2.1),
        ("Credit 9.5% Asset + 3x Kamino Kink Loop", "Credit 9.5% + 3x Loop (8.85% CAGR)", "#7c3aed", "--", 1.8),
        ("Unlevered Kamino USDC Lend (1,130d)", "Unlevered Kamino USDC (6.80% CAGR)", "#1d4ed8", "-", 1.7),
        ("U.S. 3M T-Bill (^IRX) Benchmark", "U.S. 3M T-Bill Benchmark (4.39% CAGR)", "#475569", ":", 1.5),
        ("Mid-Yield 6.5% Asset + 2x Kamino Kink Loop", "Mid-Yield 6.5% + 2x Loop (3.04% CAGR)", "#dc2626", "-.", 1.5),
    ]
    for col, label, color, ls, lw in series_cfg:
        if col in curves.columns:
            ret_pct = (curves[col] - 1.0) * 100.0
            ax.plot(curves["date"], ret_pct, label=label, color=color, linestyle=ls, linewidth=lw)
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.set_ylabel("Cumulative Net Return (%)")
    ax.set_title("B. 1,130-Day Kink-Aware Credit Loop Backtest", fontweight="bold", loc="left")
    ax.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#e2e8f0", fontsize=7.8)

    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_deepened_ecm_granger_kink.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_DIR / "solana_credit_panel.csv")
    make_fig1(df)
    make_fig2(df)
    make_fig3(df)
    make_fig4(df)
    make_fig5(df)
    print("Generated 5 figures in figures/ at 300 DPI.")


if __name__ == "__main__":
    main()
