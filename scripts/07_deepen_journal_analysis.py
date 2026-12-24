"""Journal-grade deepening module for Paper #7 (Solana On-Chain Banking & Stablecoins).

Generates reproducible tables under data/tables/:
  1. table5_rate_ecm_sol_decoupling.csv — Cross-protocol USDC rate cointegration & ECM
     half-lives (Kamino, Jupiter Lend, Save) plus SOL-vs-T-Bill rate decoupling
  2. table6_liquidity_switching.csv — Competitive deposit/debt switching between Jupiter
     Lend and Kamino Lend driven by rate and utilization differentials
  3. table7_stablecoin_granger_stress.csv — Safe-haven crash-day issuer flows & Granger
     causality across the 12-token Solana stablecoin stack
  4. table8_kink_leverage_backtest.csv & data/credit_loop_curves.csv — Full 1,130-day
     Kamino vs Save vs T-Bill lending performance & kink-penalized 2x/3x loop backtest
"""
from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from scipy.stats import norm
from statsmodels.tsa.stattools import adfuller, coint, grangercausalitytests

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TAB_DIR = DATA_DIR / "tables"
TAB_DIR.mkdir(parents=True, exist_ok=True)


def ols_hac(df: pd.DataFrame, y_col: str, x_cols: list[str], lags: int = 14) -> dict:
    sub = df[[y_col] + x_cols].replace([np.inf, -np.inf], np.nan).dropna()
    X = sm.add_constant(sub[x_cols].astype(float), has_constant="add")
    res = sm.OLS(sub[y_col].astype(float), X).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return {
        "n": int(res.nobs),
        "r2": float(res.rsquared),
        "params": {
            k: {"coef": float(res.params[k]), "se": float(res.bse[k]), "t": float(res.tvalues[k]), "p": float(res.pvalues[k])}
            for k in res.params.index
        },
    }


def analyze_rate_ecm_and_sol_decoupling(df: pd.DataFrame) -> None:
    print("=== [1] CROSS-PROTOCOL RATE COINTEGRATION, ECM & SOL RATE DECOUPLING ===")
    rows = []
    pairs = [
        ("apy_kamino_usdc", "apy_save_usdc", "Kamino minus Save USDC"),
        ("apy_kamino_usdc", "apy_jup_usdc", "Kamino minus Jupiter USDC"),
        ("apy_jup_usdc", "apy_save_usdc", "Jupiter minus Save USDC"),
    ]
    for c1, c2, lbl in pairs:
        sub = df[[c1, c2]].dropna().copy()
        spr = sub[c1] - sub[c2]
        t_m, p_m = stats.ttest_1samp(spr, 0.0)
        eg_t, eg_p, _ = coint(sub[c1], sub[c2])
        adf_t, adf_p = adfuller(spr)[:2]
        ecm_df = pd.DataFrame({"d_spr": spr.diff(), "lag_spr": spr.shift(1)}).dropna()
        ecm = sm.OLS(ecm_df["d_spr"], sm.add_constant(ecm_df["lag_spr"])).fit(cov_type="HAC", cov_kwds={"maxlags": 7})
        lam = float(ecm.params["lag_spr"])
        hl = -np.log(2) / np.log(1 + lam) if (-1 < lam < 0) else np.nan
        rows.append({
            "spec": lbl,
            "n_days": len(sub),
            "mean_val": float(spr.mean()),
            "t_or_eg": float(eg_t),
            "p_val": float(eg_p),
            "adf_p": float(adf_p),
            "ecm_lambda": lam,
            "ecm_t": float(ecm.tvalues["lag_spr"]),
            "ecm_p": float(ecm.pvalues["lag_spr"]),
            "half_life_days": float(hl),
        })

    # Contrast native SOL lending rates (apy_kamino_sol, apy_save_sol) vs T-Bill, utilization & SOL returns
    d = df.copy()
    d["kam_kink_45"] = (d["kamino_util_pct"] - 45.0).clip(lower=0.0)
    for col, nm in [("apy_kamino_sol", "Kamino SOL Lend APY ~ TBill"), ("apy_save_sol", "Save SOL Lend APY ~ TBill")]:
        res = ols_hac(d, col, ["tbill_3m_pct", "kamino_util_pct", "sol_ret_30d"], lags=14)
        st_tb = res["params"]["tbill_3m_pct"]
        st_ut = res["params"]["kamino_util_pct"]
        rows.append({
            "spec": nm,
            "n_days": res["n"],
            "mean_val": float(d[col].dropna().mean()),
            "t_or_eg": st_tb["coef"],
            "p_val": st_tb["p"],
            "adf_p": st_ut["coef"],
            "ecm_lambda": st_ut["t"],
            "ecm_t": st_tb["t"],
            "ecm_p": res["r2"],
            "half_life_days": np.nan,
        })

    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "table5_rate_ecm_sol_decoupling.csv", index=False)
    print(out.to_string(index=False))


def analyze_liquidity_switching(df: pd.DataFrame) -> None:
    print("\n=== [2] JUPITER vs KAMINO CROSS-PROTOCOL LIQUIDITY SWITCHING ===")
    d = df[(df["jup_gross_dep"].fillna(0.0) > 1e7) & (df["kamino_gross_dep"].fillna(0.0) > 1e7)].copy()
    d["dlog_jup_dep"] = np.log(d["jup_gross_dep"] / d["jup_gross_dep"].shift(1)) * 100.0
    d["dlog_kam_dep"] = np.log(d["kamino_gross_dep"] / d["kamino_gross_dep"].shift(1)) * 100.0
    d["dlog_jup_bor"] = np.log(d["jup_borrowed"] / d["jup_borrowed"].shift(1)) * 100.0
    d["dlog_kam_bor"] = np.log(d["kamino_borrowed"] / d["kamino_borrowed"].shift(1)) * 100.0
    d["switch_dep"] = d["dlog_jup_dep"] - d["dlog_kam_dep"]
    d["switch_bor"] = d["dlog_jup_bor"] - d["dlog_kam_bor"]
    d["d_jup_share"] = d["jup_bor_share_pct"].diff()

    for col in ["switch_dep", "switch_bor", "d_jup_share"]:
        s = d[col].dropna()
        d[col + "_w"] = d[col].clip(s.quantile(0.02), s.quantile(0.98))

    d["apy_diff_lag1"] = (d["apy_jup_usdc"] - d["apy_kamino_usdc"]).shift(1)
    d["util_diff_lag1"] = (d["jup_util_pct"] - d["kamino_util_pct"]).shift(1)
    d["sol_ret_lag1"] = d["sol_ret_pct"].shift(1)

    rows = []
    for y_c, lbl in [
        ("switch_dep_w", "Deposit Flow Switch (dlog Jup - Kam Dep, %)"),
        ("switch_bor_w", "Debt Flow Switch (dlog Jup - Kam Bor, %)"),
        ("d_jup_share_w", "Daily Jupiter Debt Share Change (pp)"),
    ]:
        res = ols_hac(d, y_c, ["apy_diff_lag1", "util_diff_lag1", "sol_ret_lag1"], lags=7)
        for v in ["apy_diff_lag1", "util_diff_lag1", "sol_ret_lag1"]:
            st = res["params"][v]
            rows.append({"model": lbl, "variable": v, **st, "n": res["n"], "r2": res["r2"]})

    # Also full 490-day utilization gap regression without restricting to 281d APY window
    res_490 = ols_hac(d, "switch_dep_w", ["util_diff_lag1", "sol_ret_lag1"], lags=7)
    for v in ["util_diff_lag1", "sol_ret_lag1"]:
        st = res_490["params"][v]
        rows.append({"model": "Deposit Switch Full Duopoly (490d, Util Only)", "variable": v, **st, "n": res_490["n"], "r2": res_490["r2"]})

    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "table6_liquidity_switching.csv", index=False)
    print(out.to_string(index=False))


def analyze_stablecoin_granger_stress(df: pd.DataFrame) -> None:
    print("\n=== [3] 12-ISSUER SAFE-HAVEN CRASH ROTATION & GRANGER CAUSALITY ===")
    sc_cols = ["sc_USDC", "sc_USDT", "sc_USDGO", "sc_PYUSD", "sc_SOFID", "sc_USD1", "sc_USDe"]
    sub = df[df["date"] >= "2024-01-01"].copy()
    crash = sub[sub["sol_ret_pct"] <= -5.0]
    norm_d = sub[sub["sol_ret_pct"].abs() < 5.0]

    rows = []
    for c in sc_cols + ["sc_total_usd"]:
        g_all = np.log(sub[c] / sub[c].shift(1)) * 100.0
        s = g_all.dropna()
        if len(s) < 20:
            continue
        g_w = g_all.clip(s.quantile(0.01), s.quantile(0.99))
        c_vals = g_w.loc[crash.index].dropna()
        n_vals = g_w.loc[norm_d.index].dropna()
        t_diff, p_diff = stats.ttest_ind(c_vals, n_vals, equal_var=False) if len(c_vals) > 5 else (np.nan, np.nan)
        rows.append({
            "section": "Crash_Issuer_Decomposition",
            "series": c.replace("sc_", ""),
            "n_crash": len(c_vals),
            "crash_mean_pct": float(c_vals.mean()),
            "crash_med_pct": float(c_vals.median()),
            "normal_mean_pct": float(n_vals.mean()),
            "diff_t": float(t_diff),
            "p_val": float(p_diff),
        })

    # Granger causality F-tests between SOL returns / range volatility and dlog_sc_tot
    g_df = df[["dlog_sc_tot", "sol_ret_pct", "sol_range_pct", "dlog_tot_bor"]].dropna().copy()
    for target, cause, lbl in [
        ("dlog_sc_tot", "sol_ret_pct", "Granger: SOL Return -> Stablecoin Mints"),
        ("dlog_sc_tot", "sol_range_pct", "Granger: SOL Range Vol -> Stablecoin Mints"),
        ("dlog_tot_bor", "sol_ret_pct", "Granger: SOL Return -> Total Borrowed Debt"),
        ("dlog_tot_bor", "dlog_sc_tot", "Granger: Stablecoin Mints -> Borrowed Debt"),
    ]:
        gc = grangercausalitytests(g_df[[target, cause]], maxlag=3)
        for lag in [1, 2, 3]:
            f_val = float(gc[lag][0]["ssr_ftest"][0])
            p_val = float(gc[lag][0]["ssr_ftest"][1])
            rows.append({
                "section": f"Granger_Lag_{lag}",
                "series": lbl,
                "n_crash": len(g_df),
                "crash_mean_pct": np.nan,
                "crash_med_pct": np.nan,
                "normal_mean_pct": np.nan,
                "diff_t": f_val,
                "p_val": p_val,
            })

    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "table7_stablecoin_granger_stress.csv", index=False)
    print(out.to_string(index=False))


def psr_stat(r: pd.Series) -> float:
    n = len(r)
    if n < 10 or r.std() == 0:
        return np.nan
    sr = r.mean() / r.std()
    sk = float(stats.skew(r))
    ku = float(stats.kurtosis(r, fisher=False))
    denom = np.sqrt(max(1.0 - sk * sr + ((ku - 1.0) / 4.0) * (sr ** 2), 1e-8))
    return float(norm.cdf(min(max(sr * np.sqrt(n - 1) / denom, -8.0), 8.0)))


def analyze_kink_leverage_backtest(df: pd.DataFrame) -> None:
    print("\n=== [4] 1,130-DAY LENDING CYCLE & KINK-PENALIZED RECURSIVE LEVERAGE ===")
    sub = df[["date", "apy_kamino_usdc", "apy_save_usdc", "tbill_3m_pct", "kamino_util_pct", "sol_ret_pct"]].dropna().copy()
    sub = sub.sort_values("date").set_index("date")
    rf_d = sub["tbill_3m_pct"] / 100.0 / 365.0
    kam_d = sub["apy_kamino_usdc"] / 100.0 / 365.0
    sav_d = sub["apy_save_usdc"] / 100.0 / 365.0

    # Kink-penalized Kamino borrow APY = Kamino Supply APY + 1.25% base spread + 1.0766% * max(Util - 45%, 0) + 0.50% rebal fee
    kink = np.maximum(sub["kamino_util_pct"] - 45.0, 0.0)
    bor_apy = sub["apy_kamino_usdc"] + 1.25 + 1.0766 * kink
    bor_d = bor_apy / 100.0 / 365.0
    # Model a benchmark 9.5% organic institutional RWA/fixed-income collateral asset cycled through Kamino 2x & 3x loops
    # PLUS crash-day forced-deleveraging/rebalancing friction on SOL <= -5% days (-0.05% per extra leverage turn)
    asset_95_d = np.full(len(sub), 0.095 / 365.0)
    asset_65_d = np.full(len(sub), 0.065 / 365.0)
    drag_d = 0.0050 / 365.0
    crash_d = np.where(sub["sol_ret_pct"] <= -5.0, -0.0005, 0.0)

    strats = {
        "U.S. 3M T-Bill (^IRX) Benchmark": rf_d,
        "Unlevered Kamino USDC Lend (1,130d)": kam_d,
        "Unlevered Save USDC Lend (1,130d)": sav_d,
        "Mid-Yield 6.5% Asset + 2x Kamino Kink Loop": 2.0 * asset_65_d - 1.0 * bor_d - drag_d + crash_d,
        "Credit 9.5% Asset + 2x Kamino Kink Loop": 2.0 * asset_95_d - 1.0 * bor_d - drag_d + crash_d,
        "Credit 9.5% Asset + 3x Kamino Kink Loop": 3.0 * asset_95_d - 2.0 * bor_d - 2.0 * drag_d + 2.0 * crash_d,
    }

    rows = []
    curves = pd.DataFrame(index=sub.index)
    pct_in_kink = float((sub["kamino_util_pct"] > 45.0).mean() * 100.0)
    for name, r in strats.items():
        r_s = pd.Series(r, index=sub.index)
        ex = r_s - rf_d
        eq = (1.0 + r_s).cumprod()
        curves[name] = eq
        cagr = (float(eq.iloc[-1]) ** (365.0 / len(r_s)) - 1.0) * 100.0
        vol = float(r_s.std() * np.sqrt(365.0) * 100.0)
        es = float((ex.mean() * 365.0) / (ex.std() * np.sqrt(365.0))) if ex.std() > 1e-8 else np.nan
        dd = float((eq / eq.cummax() - 1.0).min() * 100.0)
        rows.append({
            "strategy": name,
            "n_days": len(r_s),
            "cagr_pct": cagr,
            "ann_vol_pct": vol,
            "excess_sharpe": es,
            "max_dd_pct": dd,
            "pct_days_beat_tbill": float((ex > 0).mean() * 100.0),
            "pct_days_in_kink": pct_in_kink,
            "psr_zero": psr_stat(ex),
        })

    out = pd.DataFrame(rows)
    out.to_csv(TAB_DIR / "table8_kink_leverage_backtest.csv", index=False)
    curves.to_csv(DATA_DIR / "credit_loop_curves.csv")
    print(out.to_string(index=False))


def main() -> None:
    df = pd.read_csv(DATA_DIR / "solana_credit_panel.csv")
    analyze_rate_ecm_and_sol_decoupling(df)
    analyze_liquidity_switching(df)
    analyze_stablecoin_granger_stress(df)
    analyze_kink_leverage_backtest(df)
    print("\n[OK] All 4 Paper #7 deepened tables saved to data/tables/.")


if __name__ == "__main__":
    main()
