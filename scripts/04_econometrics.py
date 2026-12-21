"""
Step 4 (Paper #7): Econometric tests of Solana on-chain banking (Kamino, Save,
Jupiter Lend) and multi-issuer stablecoin transmission (2023-10-12 .. 2026-12-21).
Uses Newey-West HAC (14-day lag) standard errors throughout.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TAB_DIR = DATA_DIR / "tables"


def ols_hac(df: pd.DataFrame, y_col: str, x_cols: list[str], lags: int = 14) -> dict:
    sub = df[[y_col] + x_cols].replace([np.inf, -np.inf], np.nan).dropna().copy()
    y = sub[y_col].astype(float)
    X = sm.add_constant(sub[x_cols].astype(float), has_constant="add")
    res = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    params = {}
    for k in res.params.index:
        params[k] = {"coef": float(res.params[k]), "se": float(res.bse[k]), "t": float(res.tvalues[k]), "p": float(res.pvalues[k])}
    return {"n": int(res.nobs), "r2": float(res.rsquared), "adj_r2": float(res.rsquared_adj), "params": params}


def main():
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA_DIR / "solana_credit_panel.csv")
    df["t_idx"] = np.arange(len(df), dtype=float)
    df["sol_ret_lag1"] = df["sol_ret_pct"].shift(1)
    df["dlog_sc_lag1"] = df["dlog_sc_tot"].shift(1)
    df["jup_active"] = (df["jup_borrowed"].fillna(0.0) > 1e6).astype(int)
    df["sol_down"] = df["sol_ret_pct"].clip(upper=0.0)
    df["sol_up"] = df["sol_ret_pct"].clip(lower=0.0)
    df["sol_down_lag1"] = df["sol_ret_lag1"].clip(upper=0.0)
    df["sol_up_lag1"] = df["sol_ret_lag1"].clip(lower=0.0)
    df["crash_5pct"] = (df["sol_ret_pct"] <= -5.0).astype(int)
    df["util_kink_45"] = (df["tot_util_pct"] - 45.0).clip(lower=0.0)
    df["kam_kink_45"] = (df["kamino_util_pct"] - 45.0).clip(lower=0.0)

    # =========================================================================
    # TABLE 1 / H1: Evolution of Solana Credit Markets & Stablecoins
    # =========================================================================
    eras = [
        ("E1: Kamino Ascent (23Q4–24Q2)", "2023-10-12", "2024-06-30"),
        ("E2: Leverage Boom (24Q3–25Q2)", "2024-07-01", "2025-06-30"),
        ("E3: Jupiter Lend Entry (25Q3–26Q1)", "2025-07-01", "2026-03-31"),
        ("E4: Multi-Issuer Maturity (26Q2–Q4)", "2026-04-01", "2026-12-21"),
    ]
    t1_rows = []
    for nm, d0, d1 in eras:
        sub = df[(df["date"] >= d0) & (df["date"] <= d1)]
        t1_rows.append({
            "era": nm,
            "days": len(sub),
            "mean_tot_dep_B": float(sub["tot_gross_dep"].mean() / 1e9),
            "mean_tot_bor_B": float(sub["tot_borrowed"].mean() / 1e9),
            "mean_tot_util_pct": float(sub["tot_util_pct"].mean()),
            "kamino_bor_share_pct": float(sub["kamino_bor_share_pct"].mean()),
            "jup_bor_share_pct": float(sub["jup_bor_share_pct"].mean()),
            "solend_bor_share_pct": float(sub["solend_bor_share_pct"].mean()),
            "mean_sc_total_B": float(sub["sc_total_usd"].mean() / 1e9),
            "sc_duopoly_share_pct": float(sub["sc_duopoly_share_pct"].mean()),
            "sc_hhi": float(sub["sc_hhi"].mean()),
            "mean_kam_usdc_apy": float(sub["apy_kamino_usdc"].mean()),
            "mean_save_usdc_apy": float(sub["apy_save_usdc"].mean()),
            "mean_tbill_3m_pct": float(sub["tbill_3m_pct"].mean()),
        })
    t1_df = pd.DataFrame(t1_rows)
    t1_df.to_csv(TAB_DIR / "table1_credit_regimes.csv", index=False)
    print("\n--- Table 1: Solana Credit & Stablecoin Eras ---")
    print(t1_df[["era", "mean_tot_dep_B", "mean_tot_bor_B", "mean_tot_util_pct", "kamino_bor_share_pct",
                 "jup_bor_share_pct", "mean_sc_total_B", "sc_duopoly_share_pct", "mean_kam_usdc_apy", "mean_tbill_3m_pct"]].to_string(index=False))

    # =========================================================================
    # TABLE 2 / H2: Pro-Cyclical Leverage & Stablecoin-to-Credit Transmission
    # =========================================================================
    x_h2 = ["sol_ret_pct", "sol_ret_lag1", "dlog_sc_tot", "dlog_sc_lag1", "sol_range_pct", "d_tbill_bps"]
    m_bor = ols_hac(df, "dlog_tot_bor", x_h2)
    m_dep = ols_hac(df, "dlog_tot_dep", x_h2)
    m_util = ols_hac(df, "d_tot_util", x_h2)
    m_kam_bor = ols_hac(df, "dlog_kam_bor", x_h2)

    t2_rows = []
    for nm, res in [
        ("Daily Debt Growth dlog(Total Borrowed %)", m_bor),
        ("Daily Deposit Growth dlog(Gross Dep %)", m_dep),
        ("Daily Utilization Change (pp)", m_util),
        ("Daily Kamino Debt Growth (%)", m_kam_bor),
    ]:
        for v, st in res["params"].items():
            t2_rows.append({"model": nm, "variable": v, **st, "n": res["n"], "r2": res["r2"]})
    pd.DataFrame(t2_rows).to_csv(TAB_DIR / "table2_credit_transmission.csv", index=False)
    print("\n--- Table 2: Credit Transmission (HAC) ---")
    for lbl, res in [("dlog Total Borrowed", m_bor), ("dlog Total Deposits", m_dep), ("d Util (pp)", m_util)]:
        p = res["params"]
        print(f"  {lbl:22s}: sol_ret={p['sol_ret_pct']['coef']:+.4f} (t={p['sol_ret_pct']['t']:+.2f}), "
              f"dlog_sc={p['dlog_sc_tot']['coef']:+.4f} (t={p['dlog_sc_tot']['t']:+.2f}), "
              f"dlog_sc_lag1={p['dlog_sc_lag1']['coef']:+.4f} (t={p['dlog_sc_lag1']['t']:+.2f}), n={res['n']}")

    # =========================================================================
    # TABLE 3 / H3: Kinked Utilization Pricing, T-Bill Pass-Through & Jup Entry
    # =========================================================================
    m_apy_kam = ols_hac(df, "apy_kamino_usdc", ["kamino_util_pct", "kam_kink_45", "tbill_3m_pct", "sol_ret_30d", "jup_bor_share_pct"])
    m_apy_jup = ols_hac(df, "apy_jup_usdc", ["jup_util_pct", "tbill_3m_pct", "sol_ret_30d", "jup_bor_share_pct"])
    m_apy_save = ols_hac(df, "apy_save_usdc", ["solend_util_pct", "tbill_3m_pct", "sol_ret_30d", "jup_bor_share_pct"])
    m_spr_kam = ols_hac(df, "usdc_tbill_spread_kam", ["kamino_util_pct", "kam_kink_45", "sol_ret_30d", "jup_bor_share_pct", "sol_range_pct"])

    t3_rows = []
    for nm, res in [
        ("Kamino USDC Supply APY (%)", m_apy_kam),
        ("Jupiter Lend USDC Supply APY (%)", m_apy_jup),
        ("Save/Solend USDC Supply APY (%)", m_apy_save),
        ("Kamino USDC Excess Spread over 3M T-Bill (%)", m_spr_kam),
    ]:
        for v, st in res["params"].items():
            t3_rows.append({"model": nm, "variable": v, **st, "n": res["n"], "r2": res["r2"]})
    pd.DataFrame(t3_rows).to_csv(TAB_DIR / "table3_kink_rate_passthrough.csv", index=False)
    print("\n--- Table 3: Utilization Kink, T-Bill Pass-Through & Jupiter Competition ---")
    pk = m_apy_kam["params"]
    print(f"  Kamino USDC APY: util={pk['kamino_util_pct']['coef']:+.4f} (t={pk['kamino_util_pct']['t']:+.2f}), "
          f"kink>45%={pk['kam_kink_45']['coef']:+.4f} (t={pk['kam_kink_45']['t']:+.2f}), "
          f"TBill={pk['tbill_3m_pct']['coef']:+.4f} (t={pk['tbill_3m_pct']['t']:+.2f}), "
          f"jup_share={pk['jup_bor_share_pct']['coef']:+.4f} (t={pk['jup_bor_share_pct']['t']:+.2f}), R2={m_apy_kam['r2']:.3f}")

    # =========================================================================
    # TABLE 4 / H4: Crash Deleveraging Asymmetry (Downside vs Upside SOL Shocks)
    # =========================================================================
    m_crash_bor = ols_hac(df, "dlog_tot_bor", ["sol_down", "sol_up", "dlog_sc_tot", "sol_range_pct"])
    m_crash_dep = ols_hac(df, "dlog_tot_dep", ["sol_down", "sol_up", "dlog_sc_tot", "sol_range_pct"])
    m_crash_util = ols_hac(df, "d_tot_util", ["sol_down", "sol_up", "dlog_sc_tot", "sol_range_pct"])
    m_crash_bor_lag1 = ols_hac(df, "dlog_tot_bor", ["sol_down_lag1", "sol_up_lag1", "dlog_sc_lag1", "sol_range_pct"])
    m_crash_dep_lag1 = ols_hac(df, "dlog_tot_dep", ["sol_down_lag1", "sol_up_lag1", "dlog_sc_lag1", "sol_range_pct"])
    m_crash_util_lag1 = ols_hac(df, "d_tot_util", ["sol_down_lag1", "sol_up_lag1", "dlog_sc_lag1", "sol_range_pct"])

    # Winsorized 1-99% post-launch (2024+) crash cells + asymmetric lagged SOL return
    c_grp = df[df["date"] >= "2024-01-01"].dropna(subset=["sol_ret_pct", "sol_ret_lag1", "dlog_tot_bor", "dlog_tot_dep", "d_tot_util", "dlog_sc_tot"]).copy()
    for c in ["dlog_tot_bor", "dlog_tot_dep", "dlog_sc_tot"]:
        c_grp[f"{c}_w"] = c_grp[c].clip(c_grp[c].quantile(0.01), c_grp[c].quantile(0.99))
    c_grp["regime"] = np.where(c_grp["sol_ret_pct"] <= -5.0, "Crash Days (SOL <= -5%)",
                               np.where(c_grp["sol_ret_pct"] >= 5.0, "Rally Days (SOL >= +5%)", "Normal Days (|SOL| < 5%)"))
    cells = c_grp.groupby("regime")[["sol_ret_pct", "dlog_tot_bor_w", "dlog_tot_dep_w", "d_tot_util", "dlog_sc_tot_w"]].agg(["count", "mean", "median"])
    cell_flat = pd.DataFrame({
        "regime": cells.index,
        "n_days": cells[("sol_ret_pct", "count")].values,
        "mean_sol_ret_pct": cells[("sol_ret_pct", "mean")].values,
        "mean_dlog_borrowed_w": cells[("dlog_tot_bor_w", "mean")].values,
        "med_dlog_borrowed_w": cells[("dlog_tot_bor_w", "median")].values,
        "mean_dlog_deposits_w": cells[("dlog_tot_dep_w", "mean")].values,
        "mean_d_util_pp": cells[("d_tot_util", "mean")].values,
        "mean_dlog_sc_w": cells[("dlog_tot_sc_w", "mean")] if False else cells[("dlog_sc_tot_w", "mean")].values,
        "med_dlog_sc_w": cells[("dlog_sc_tot_w", "median")].values,
    })
    cell_flat.to_csv(TAB_DIR / "table4_crash_cells.csv", index=False)

    t4_rows = []
    for nm, res in [
        ("Asymmetric Borrowing dlog(Borrowed)", m_crash_bor),
        ("Asymmetric Deposits dlog(Deposits)", m_crash_dep),
        ("Asymmetric Utilization d(Util pp)", m_crash_util),
        ("Snapshot-Aligned Asymmetric Borrowing (t-1)", m_crash_bor_lag1),
        ("Snapshot-Aligned Asymmetric Deposits (t-1)", m_crash_dep_lag1),
        ("Snapshot-Aligned Asymmetric Utilization (t-1)", m_crash_util_lag1),
    ]:
        for v, st in res["params"].items():
            t4_rows.append({"model": nm, "variable": v, **st, "n": res["n"], "r2": res["r2"]})
    pd.DataFrame(t4_rows).to_csv(TAB_DIR / "table4_crash_asymmetry.csv", index=False)
    print("\n--- Table 4: Crash Stress Deleveraging vs Deposits ---")
    print(cell_flat.to_string(index=False))
    print("\n--- Table 4b: Snapshot-Aligned (t-1) Downside vs Upside Slopes ---")
    for lbl, res in [("Borrowed (t-1)", m_crash_bor_lag1), ("Deposits (t-1)", m_crash_dep_lag1), ("Util pp (t-1)", m_crash_util_lag1)]:
        p = res["params"]
        print(f"  {lbl:16s}: down_lag1={p['sol_down_lag1']['coef']:+.4f} (t={p['sol_down_lag1']['t']:+.2f}), "
              f"up_lag1={p['sol_up_lag1']['coef']:+.4f} (t={p['sol_up_lag1']['t']:+.2f}), R2={res['r2']:.3f}")

    summary = {
        "n_days": int(len(df)),
        "date_min": str(df["date"].min()),
        "date_max": str(df["date"].max()),
        "m_bor": m_bor,
        "m_dep": m_dep,
        "m_util": m_util,
        "m_kam_bor": m_kam_bor,
        "m_apy_kam": m_apy_kam,
        "m_apy_jup": m_apy_jup,
        "m_apy_save": m_apy_save,
        "m_spr_kam": m_spr_kam,
        "m_crash_bor": m_crash_bor,
        "m_crash_dep": m_crash_dep,
        "m_crash_util": m_crash_util,
        "m_crash_bor_lag1": m_crash_bor_lag1,
        "m_crash_dep_lag1": m_crash_dep_lag1,
        "m_crash_util_lag1": m_crash_util_lag1,
    }
    (DATA_DIR / "econometric_results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("\nSaved Paper #7 tables & econometric_results.json.")


if __name__ == "__main__":
    main()
