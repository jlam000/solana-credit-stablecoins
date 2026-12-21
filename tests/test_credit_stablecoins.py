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
    for tab in [
        "table1_credit_regimes.csv",
        "table2_credit_transmission.csv",
        "table3_kink_rate_passthrough.csv",
        "table4_crash_cells.csv",
        "table4_crash_asymmetry.csv",
    ]:
        assert (ROOT / "data" / "tables" / tab).exists(), f"Missing table {tab}"
