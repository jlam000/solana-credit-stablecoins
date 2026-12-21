"""
Step 3 (Paper #7): Build unified daily Solana On-Chain Credit, Utilization,
Multi-Issuer Stablecoin, and Money-Market Yield Panel (2023-10-12 .. 2026-12-21).
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


def main():
    lb = pd.read_csv(DATA_DIR / "solana_lending_tvl_borrow.csv")
    sc = pd.read_csv(DATA_DIR / "solana_stablecoins_daily.csv")
    yc = pd.read_csv(DATA_DIR / "solana_yield_charts.csv.gz")
    mc = pd.read_csv(DATA_DIR / "macro_crypto_rates.csv")

    # Compute gross deposits (= net TVL + borrowed) & utilization (%) per protocol
    for p in ["kamino", "solend", "jup", "marginfi"]:
        net_v = lb[f"{p}_tvl"].fillna(0.0)
        bor_v = lb[f"{p}_borrowed"].fillna(0.0)
        lb[f"{p}_gross_dep"] = np.where(lb[f"{p}_tvl"].notna(), net_v + bor_v, np.nan)
        lb[f"{p}_util_pct"] = np.where(lb[f"{p}_gross_dep"] > 1e5, bor_v / lb[f"{p}_gross_dep"] * 100.0, np.nan)

    lb["tot_net_tvl"] = lb[["kamino_tvl", "solend_tvl", "jup_tvl", "marginfi_tvl"]].fillna(0.0).sum(axis=1)
    lb["tot_borrowed"] = lb[["kamino_borrowed", "solend_borrowed", "jup_borrowed", "marginfi_borrowed"]].fillna(0.0).sum(axis=1)
    lb["tot_gross_dep"] = lb["tot_net_tvl"] + lb["tot_borrowed"]
    lb["tot_util_pct"] = np.where(lb["tot_gross_dep"] > 1e6, lb["tot_borrowed"] / lb["tot_gross_dep"] * 100.0, np.nan)
    lb["kamino_bor_share_pct"] = np.where(lb["tot_borrowed"] > 1e5, lb["kamino_borrowed"].fillna(0.0) / lb["tot_borrowed"] * 100.0, np.nan)
    lb["jup_bor_share_pct"] = np.where(lb["tot_borrowed"] > 1e5, lb["jup_borrowed"].fillna(0.0) / lb["tot_borrowed"] * 100.0, np.nan)
    lb["solend_bor_share_pct"] = np.where(lb["tot_borrowed"] > 1e5, lb["solend_borrowed"].fillna(0.0) / lb["tot_borrowed"] * 100.0, np.nan)

    # Select longest key USDC & SOL money-market yield pools cleanly by pool ID
    # d2141a59... = kamino-lend USDC SOL/BTC (1130 pts); 525b2dab... = kamino-lend SOL (1130 pts)
    # dde4c16c... = save USDC Main (1666 pts); 1170b465... = save SOL Main (1668 pts)
    # d783c8df... = jupiter-lend USDC Earn (281 pts)
    yc_piv = yc.pivot_table(index="date", columns="pool", values="apy", aggfunc="last")
    pool_map = {
        "d2141a59-c199-4be7-8d4b-c8223954836b": "apy_kamino_usdc",
        "525b2dab-ea6a-4cbc-a07f-84ce561d1f83": "apy_kamino_sol",
        "dde4c16c-504d-470b-9404-006287ce0906": "apy_save_usdc",
        "1170b465-309b-4026-b10d-abdf7b1ac369": "apy_save_sol",
        "d783c8df-e2ed-44b4-8317-161ccc1b5f06": "apy_jup_usdc",
    }
    apys = pd.DataFrame(index=yc_piv.index)
    for pid, col in pool_map.items():
        if pid in yc_piv.columns:
            apys[col] = yc_piv[pid]
    apys = apys.reset_index()

    # Clean stablecoin shares & HHI across top tracked USD stablecoins
    sc_cols = [c for c in sc.columns if c.startswith("sc_") and c not in {"sc_total_usd", "sc_pegged_usd", "sc_pegged_eur"}]
    sc_sub = sc[sc_cols].fillna(0.0)
    sc_sum = sc_sub.sum(axis=1).replace(0.0, np.nan)
    sc["sc_duopoly_share_pct"] = (sc.get("sc_USDC", 0.0).fillna(0.0) + sc.get("sc_USDT", 0.0).fillna(0.0)) / sc["sc_total_usd"].replace(0.0, np.nan) * 100.0
    sc["sc_hhi"] = ((sc_sub.div(sc_sum, axis=0)) ** 2).sum(axis=1) * 10000.0

    # Merge onto Kamino era daily panel (2023-10-12 .. 2026-12-21)
    df = lb.merge(sc, on="date", how="left").merge(apys, on="date", how="left").merge(mc, on="date", how="left")
    df = df[df["date"] >= "2023-10-12"].sort_values("date").reset_index(drop=True)
    df["tbill_3m_pct"] = df["tbill_3m_pct"].ffill().bfill()

    # Daily changes & returns
    df["sol_ret_pct"] = np.log(df["sol_close"] / df["sol_close"].shift(1)) * 100.0
    df["btc_ret_pct"] = np.log(df["btc_close"] / df["btc_close"].shift(1)) * 100.0
    df["sol_ret_30d"] = np.log(df["sol_close"] / df["sol_close"].shift(30)) * 100.0
    df["dlog_sc_tot"] = np.log(df["sc_total_usd"] / df["sc_total_usd"].shift(1)) * 100.0
    df["dlog_tot_bor"] = np.log(df["tot_borrowed"] / df["tot_borrowed"].shift(1)) * 100.0
    df["dlog_tot_dep"] = np.log(df["tot_gross_dep"] / df["tot_gross_dep"].shift(1)) * 100.0
    df["dlog_kam_bor"] = np.log(df["kamino_borrowed"] / df["kamino_borrowed"].shift(1)) * 100.0
    df["dlog_kam_dep"] = np.log(df["kamino_gross_dep"] / df["kamino_gross_dep"].shift(1)) * 100.0
    df["d_tot_util"] = df["tot_util_pct"].diff()
    df["d_kam_util"] = df["kamino_util_pct"].diff()
    df["d_tbill_bps"] = df["tbill_3m_pct"].diff() * 100.0
    df["usdc_tbill_spread_kam"] = df.get("apy_kamino_usdc") - df["tbill_3m_pct"]
    df["usdc_tbill_spread_save"] = df.get("apy_save_usdc") - df["tbill_3m_pct"]

    df.to_csv(DATA_DIR / "solana_credit_panel.csv", index=False)
    print(f"Saved solana_credit_panel.csv: {len(df)} days ({df['date'].min()} .. {df['date'].max()})")
    print(f"Latest Tot Borrowed=${df['tot_borrowed'].iloc[-1]/1e9:.2f}B, Tot Gross Dep=${df['tot_gross_dep'].iloc[-1]/1e9:.2f}B, Util={df['tot_util_pct'].iloc[-1]:.1f}%, SC=${df['sc_total_usd'].iloc[-1]/1e9:.2f}B")


if __name__ == "__main__":
    main()
