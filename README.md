# On-Chain Banking Without Central Banks: Credit Utilization Kinks, Competition, and Multi-Issuer Stablecoin Transmission on Solana

[![CI Tests](https://github.com/jlam000/solana-credit-stablecoins/actions/workflows/ci.yml/badge.svg)](https://github.com/jlam000/solana-credit-stablecoins/actions/workflows/ci.yml)

**Author:** Dr. Tsz Leung Lam (Independent Researcher, Hong Kong)  
**JEL Classification:** G21, G23, E43, E51  
**Sample:** `2023-10-12` to `2026-12-21` ($N = 1,167$ daily observations)

## Overview

This replication package examines Solana's on-chain credit architecture—**Kamino Lend**, **Jupiter Lend**, **Save (Solend)**, and **Marginfi**—paired with **12 circulating Solana stablecoins** (\$12.85B on December 21, 2026) and U.S. **3-month Treasury bill yields** (`^IRX`). Restoring borrowed debt excluded from standard net TVL feeds (`Gross Deposits = Net TVL + Borrowed`), we document:

1. **Contestable Credit & Issuer De-Concentration (H1):** Kamino Lend's share of Solana borrowing fell from **90.11%** (2024 Q3–2025 Q2) to **48.62%** (2026 Q2–Q4) as **Jupiter Lend** scaled to **44.19%** (\$812.51M vs. Kamino \$585.34M on December 21, 2026). Concurrently, the `USDC+USDT` duopoly fell from **98.69%** to **67.52%** (HHI falling from 6,128 to 3,114) amid institutional issuers (`USDGO`, `PYUSD`, `SOFID`, `USD1`, `USDG`).
2. **Collateral-Driven Credit Transmission (H2):** Prior-day SOL returns drive next-snapshot debt expansion ($\beta = +0.5484$, Newey-West HAC $t = +11.31$) and gross deposit growth ($\beta = +0.7121$, $t = +27.49$, $R^2 = 0.597$), while lagged stablecoin supply growth significantly expands deposits ($\beta = +0.1068$, $t = +2.07$).
3. **Kinked Pricing, T-Bill Pass-Through, & Spread Compression (H3):** Kamino's USDC excess spread over 3M T-Bills steepens by **+1.08 pp** above the 45% utilization kink ($t = +2.25$, $p = 0.024$) and compresses by **-6.57 bps** per 1 percentage point of borrowing share captured by Jupiter Lend ($t = -3.69$, $p = 0.00023$).
4. **Crash Deleveraging vs. Stablecoin Safe-Haven Bid (H4):** Snapshot-aligned borrowing drops more steeply on SOL crashes ($+0.6121$, $t = +10.86$) than it grows on rallies ($+0.4708$, $t = +5.10$), yet Solana stablecoin supply grows **+0.16% mean** (+0.17% median) across 89 severe crash days ($\text{SOL} \le -5\%$).

## Repository Layout

- `paper/PAPER.md`, `paper/PAPER.docx`, `paper/PAPER.pdf` — Full research manuscript
- `paper/arxiv/` — arXiv-ready LaTeX bundle (`main.tex`, `figures/*.png`, `arxiv_submission.tar.gz`)
- `scripts/02_fetch_all_data.py` — Fetches DeFiLlama protocol TVL/borrowed, yields, stablecoins, Binance `SOLUSDT`/`BTCUSDT`, and Yahoo `^IRX`
- `scripts/03_build_panel.py` — Reconstructs gross deposits, utilization, issuer HHI, and merges the 1,167-day panel
- `scripts/04_econometrics.py` — Runs Newey-West HAC (14-lag) regressions and generates `data/tables/`
- `scripts/05_make_figures.py` — Generates four 300-DPI figures in `figures/`
- `scripts/06_export_paper.py` — Exports `.docx` and `.pdf` versions of the manuscript
- `tests/test_credit_stablecoins.py` — Reproducibility and integrity test suite (`pytest`)

## Quickstart

```bash
pip install -r requirements.txt
python run_all.py --skip-fetch   # Reproduce econometrics, figures, and paper from archived panel
pytest -v                        # Verify dataset, regressions, and output artifacts
```
