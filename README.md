# On-Chain Banking Without Central Banks: Credit Utilization Kinks, Competition, and Multi-Issuer Stablecoin Transmission on Solana

[![CI Tests](https://github.com/jlam000/solana-credit-stablecoins/actions/workflows/ci.yml/badge.svg)](https://github.com/jlam000/solana-credit-stablecoins/actions/workflows/ci.yml)

**Author:** Dr. Tsz Leung Lam (Independent Researcher, Hong Kong)  
**JEL Classification:** G21, G23, E43, E51  
**Sample:** `2023-10-12` to `2026-12-21` ($N = 1,167$ daily observations)

## Overview

This replication package examines Solana's on-chain credit architecture—**Kamino Lend**, **Jupiter Lend**, **Save (Solend)**, and **Marginfi**—paired with **12 circulating Solana stablecoins** (\$12.85B on December 21, 2026) and U.S. **3-month Treasury bill yields** (`^IRX`). Restoring borrowed debt excluded from standard net TVL feeds (`Gross Deposits = Net TVL + Borrowed`), we document:

1. **Contestable Credit & Issuer De-Concentration (H1):** Kamino Lend's share of Solana borrowing fell from **90.11%** (2024 Q3–2025 Q2) to **48.62%** (2026 Q2–Q4) as **Jupiter Lend** scaled to **44.19%** (\$812.51M vs. Kamino \$585.34M on December 21, 2026). Concurrently, the `USDC+USDT` duopoly fell from **98.69%** to **67.52%** (HHI falling from 6,128 to 3,114) amid institutional issuers (`USDGO`, `PYUSD`, `SOFID`, `USD1`, `USDG`).
2. **Collateral-Driven Credit Transmission (H2):** Prior-day SOL returns drive next-snapshot debt expansion ($\beta = +0.5484$, Newey-West HAC $t = +11.31$) and gross deposit growth ($\beta = +0.7121$, $t = +27.49$, $R^2 = 0.597$), while lagged stablecoin supply growth significantly expands deposits ($\beta = +0.1068$, $t = +2.07$).
3. **Kinked Pricing, T-Bill Pass-Through, ECM Cointegration, & Spread Compression (H3):** Kamino's USDC excess spread over 3M T-Bills steepens by **+1.08 pp** above the 45% utilization kink ($t = +2.25$, $p = 0.024$) and compresses by **-6.57 bps** per 1 percentage point of borrowing share captured by Jupiter Lend ($t = -3.69$, $p = 0.00023$). Kamino–Save USDC rates remain tightly cointegrated (**0.62-day half-life**, $p = 0.032$) whereas native SOL lending rates reject T-Bill pass-through (`-0.26`, $p = 0.23$), and SOL crashes shift duopoly deposits toward Jupiter (`-0.120`, $t = -2.77$).
4. **Crash Deleveraging, 3-Day Granger Transmission, & Kink Loop Backtest (H4):** Snapshot-aligned borrowing drops more steeply on SOL crashes ($+0.6121$, $t = +10.86$) than it grows on rallies ($+0.4708$, $t = +5.10$), yet Solana stablecoin supply grows **+0.16% mean** (+0.17% median) across 89 severe crash days ($\text{SOL} \le -5\%$) led by `USD1` (+0.98%), `PYUSD` (+0.88%), and `USDC` (+0.18%) while `USDGO` contracts (`-0.51%`, $p = 0.00059$). Bivariate Granger causality identifies a 3-day transmission lag from fresh stablecoin mints to borrowed debt ($F = 14.90$, $p = 1.59 \times 10^{-9}$), and a 1,130-day kink-aware credit loop backtest shows **2x leverage** (`+9.41%` CAGR, Excess Sharpe `+11.57`, `-0.72%` MaxDD) beats **3x leverage** (`+8.85%` CAGR, Excess Sharpe `+5.25`, `-4.40%` MaxDD).

## Repository Layout

- `paper/PAPER.md`, `paper/PAPER.docx`, `paper/PAPER.pdf` — Full research manuscript
- `paper/arxiv/` — arXiv-ready LaTeX bundle (`main.tex`, `figures/*.png`, `arxiv_submission.tar.gz`)
- `scripts/02_fetch_all_data.py` — Fetches DeFiLlama protocol TVL/borrowed, yields, stablecoins, Binance `SOLUSDT`/`BTCUSDT`, and Yahoo `^IRX`
- `scripts/03_build_panel.py` — Reconstructs gross deposits, utilization, issuer HHI, and merges the 1,167-day panel
- `scripts/04_econometrics.py` — Runs Newey-West HAC (14-lag) regressions and generates `data/tables/`
- `scripts/07_deepen_journal_analysis.py` — Runs cross-venue ECM cointegration, SOL-rate placebo, duopoly switching, multi-issuer Granger causality, and 1,130-day kink-loop backtest (`table5`–`table8`)
- `scripts/05_make_figures.py` — Generates five 300-DPI figures in `figures/`
- `scripts/06_export_paper.py` — Exports `.docx` and `.pdf` versions of the manuscript
- `tests/test_credit_stablecoins.py` — Reproducibility and integrity test suite (`pytest`)

## Quickstart

```bash
pip install -r requirements.txt
python run_all.py --skip-fetch   # Reproduce econometrics, figures, and paper from archived panel
pytest -v                        # Verify dataset, regressions, and output artifacts
```
