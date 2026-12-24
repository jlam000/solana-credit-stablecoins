"""Verification suite for Solana Credit & Stablecoins replication artifacts."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_panel_integrity():
    panel_path = ROOT / "data" / "solana_credit_panel.csv"
    assert panel_path.exists(), "Merged daily panel missing"
    df = pd.read_csv(panel_path)
    assert len(df) >= 1160, f"Expected >= 1160 daily rows, got {len(df)}"
    for col in [
        "date", "tot_gross_dep", "tot_borrowed", "tot_util_pct",
        "kamino_bor_share_pct", "jup_bor_share_pct",
        "sc_total_usd", "sc_duopoly_share_pct", "sc_hhi",
        "apy_kamino_usdc", "tbill_3m_pct", "usdc_tbill_spread_kam",
    ]:
        assert col in df.columns, f"Missing required column {col}"
    # Check non-negative restored gross deposits & utilization bounds
    assert (df["tot_gross_dep"] >= df["tot_borrowed"]).all()
    assert (df["sc_duopoly_share_pct"] <= 100.001).all()


def test_econometric_outputs():
    res_path = ROOT / "data" / "econometric_results.json"
    assert res_path.exists(), "econometric_results.json missing"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["n_days"] >= 1160
    assert data["m_dep"]["r2"] > 0.50
    assert data["m_spr_kam"]["params"]["jup_bor_share_pct"]["coef"] < 0
    assert data["m_spr_kam"]["params"]["kam_kink_45"]["coef"] > 0


def test_re_run_econometrics():
    subprocess.run([sys.executable, str(ROOT / "scripts" / "04_econometrics.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "07_deepen_journal_analysis.py")], check=True)
    for tab in [
        "table1_credit_regimes.csv",
        "table2_credit_transmission.csv",
        "table3_kink_rate_passthrough.csv",
        "table4_crash_cells.csv",
        "table4_crash_asymmetry.csv",
        "table5_rate_ecm_sol_decoupling.csv",
        "table6_liquidity_switching.csv",
        "table7_stablecoin_granger_stress.csv",
        "table8_kink_leverage_backtest.csv",
    ]:
        assert (ROOT / "data" / "tables" / tab).exists(), f"Missing table {tab}"

    import pandas as pd

    t5 = pd.read_csv(ROOT / "data" / "tables" / "table5_rate_ecm_sol_decoupling.csv")
    ks = t5.loc[t5["spec"].str.contains("Kamino minus Save", na=False)].iloc[0]
    assert ks["half_life_days"] < 1.0

    t7 = pd.read_csv(ROOT / "data" / "tables" / "table7_stablecoin_granger_stress.csv")
    g3 = t7.loc[t7["section"].str.contains("Granger", na=False) & t7["series"].str.contains("Stablecoin Mints -> Borrowed", na=False)]
    assert (g3["p_val"] < 1e-6).any()

    t8 = pd.read_csv(ROOT / "data" / "tables" / "table8_kink_leverage_backtest.csv")
    c2 = float(t8.loc[t8["strategy"].str.contains("Credit 9.5%", na=False) & t8["strategy"].str.contains("2x", na=False), "cagr_pct"].iloc[0])
    c3 = float(t8.loc[t8["strategy"].str.contains("Credit 9.5%", na=False) & t8["strategy"].str.contains("3x", na=False), "cagr_pct"].iloc[0])
    assert c2 > c3
    assert (ROOT / "figures" / "fig5_deepened_ecm_granger_kink.png").exists()
