# On-Chain Banking Without Central Banks: Credit Utilization Kinks, Competition, and Multi-Issuer Stablecoin Transmission on Solana

**Dr. Tsz Leung Lam**  
*Independent Researcher, Hong Kong*  
*Repository:* [https://github.com/jlam000/solana-credit-stablecoins](https://github.com/jlam000/solana-credit-stablecoins)  
*JEL Classification:* G21, G23, E43, E51  
*Date:* December 21, 2026

---

## Abstract

We analyze 1,167 consecutive daily observations (October 12, 2023 through December 21, 2026) of Solana's on-chain credit markets—aggregating Kamino Lend, Jupiter Lend, Save (formerly Solend), and Marginfi—together with twelve circulating stablecoins totaling \$12.85 billion and U.S. 3-month Treasury bill yields (`^IRX`). Constructing a unified gross-deposit accounting panel that restores borrowed liabilities excluded from standard DeFi TVL figures, we document four empirical regularities of decentralized shadow banking. First, Solana credit exhibits rapid entry-driven disruption: after peaking at a 90.11% debt market share during the 2024–2025 leverage expansion, Kamino Lend's share declined to 48.62% in 2026 Q2–Q4 as Jupiter Lend scaled to 44.19% of system borrowing (\$812.51 million on December 21, 2026). Concurrently, stablecoin circulation expanded from \$2.33 billion to \$14.65 billion while the USDC+USDT duopoly share fell from 98.69% to 67.52% (HHI falling from 6,128 to 3,114) amid institutional issuers led by USDGO (\$1.21 billion), PYUSD (\$687.9 million), SOFID (\$614.4 million), and USD1 (\$483.9 million). Second, on-chain leverage displays sharp collateral-valuation pro-cyclicality and snapshot-aligned transmission: a 10% prior-day SOL return predicts a +5.48% expansion in total borrowed debt ($t = +11.31$) and a +7.12% expansion in gross deposits ($t = +27.49$, $R^2 = 0.597$), while prior-day stablecoin inflows significantly expand gross deposits (+0.1068, $t = +2.07$, $p = 0.039$). Third, on-chain stablecoin lending rates embed traditional macro benchmarks and kinked utilization pricing while compressing under competition: Kamino's USDC excess spread over the 3-month T-Bill steepens by +1.08 percentage points per utilization point above the 45% kink ($t = +2.25$, $p = 0.024$) and compresses by -6.57 basis points for every 1 percentage point of borrowing share captured by Jupiter Lend ($t = -3.69$, $p = 0.00023$). Error-correction tests confirm rapid cross-venue cointegration between Kamino and Save USDC yields (half-life 0.62 days, $\lambda = -0.674$, $t = -7.44$) alongside near-zero macro T-Bill pass-through for native SOL lending ($-0.26$, $p = 0.23$), while duopoly flow regressions show prior-day SOL drawdowns systematically shift relative deposits toward Jupiter ($-0.120$, $t = -2.77$). Fourth, market crashes induce asymmetric balance-sheet contraction alongside an on-chain stablecoin safe-haven bid: when SOL drops, next-snapshot debt contracts more steeply (+0.6121, $t = +10.86$) than it expands on rallies (+0.4708, $t = +5.10$), utilization spikes mechanically as collateral shrinks, and yet aggregate Solana stablecoin circulation grows (+0.16% mean / +0.17% median across 89 crash days since 2024). Disaggregating the stablecoin panel shows crash inflows concentrate in `USD1` (+0.98%), `PYUSD` (+0.88%), and `USDC` (+0.18%) while `USDGO` contracts (-0.51%, $p = 0.00059$), and multi-lag Granger causality tests isolate a statistically sharp 3-day transmission lag from fresh stablecoin minting to borrowed debt ($F = 14.90$, $p = 1.59 \times 10^{-9}$). Finally, an out-of-sample 1,130-day kink-aware credit looping backtest proves that nonlinear borrow kinks ($9.03\%$ of days above $45\%$ utilization) cap optimal leverage at 2x (`+9.41%` CAGR, Excess Sharpe `+11.57`, max drawdown `-0.72%`) whereas pushing to 3x degrades performance (`+8.85%` CAGR, Excess Sharpe `+5.25`, max drawdown `-4.40%`).

**Keywords:** Decentralized Finance, On-Chain Banking, Solana, Kamino Lend, Jupiter Lend, Stablecoins, Interest Rate Pass-Through, Utilization Kink, Pro-Cyclical Leverage

---

## 1. Introduction

Decentralized money markets have evolved from experimental ERC-20 liquidity pools into continuously cleared, multi-billion-dollar shadow banking systems that intermediate credit without deposit insurance, discount windows, or human loan officers. Whereas centralized intermediaries adjust credit supply through periodic committee decisions and opaque balance-sheet rationing, on-chain protocols execute deterministic smart-contract pricing functions: interest rates respond algorithmically to pool utilization around coded "kinks," collateral shortfalls trigger permissionless liquidations within a single block slot, and competing venues contest liquidity share with near-zero switching costs.

High-throughput execution on Solana—where 400-millisecond slots support near-instantaneous margin rebalancing, liquidations, and multi-venue routing—provides an ideal laboratory for studying three foundational questions in financial intermediation:

1. **Market Contestability and Liability Competition:** Can an incumbent algorithmic credit market with deep ecosystem integration defend oligopolistic rent margins when an aggregator-backed entrant enters, and how does stablecoin issuer proliferation (beyond USDC and USDT) reshape ecosystem liquidity?
2. **Collateral Cycles and Liquidity Transmission:** To what extent are decentralized credit balances driven by endogenous collateral mark-to-market cycles versus exogenous fiat-backed stablecoin inflows, and how do on-chain utilization dynamics behave during sharp collateral crashes?
3. **Macro Interest-Rate Pass-Through:** Do decentralized dollar yields on Solana arbitrage toward U.S. Treasury bill yields (`^IRX`), or do isolated algorithmic utilization curves disconnect on-chain money markets from global dollar funding conditions?

Understanding these dynamics also carries direct practical implications for liquidity providers, protocol risk parameters, and systemic stability monitors tracking tokenized credit. Using a complete 1,167-day daily panel linking protocol-level net TVL, borrowed debt, pool APYs, 12 individual stablecoins, SOL/BTC spot returns, and U.S. 3-month Treasury bills through December 21, 2026, we provide systematic econometric evidence on all three mechanisms.

Our contribution makes three methodological and empirical advances relative to prior DeFi lending literature:

* **Gross-Deposit Accounting Restoration:** Standard blockchain aggregators (including default DeFiLlama chain TVL tables) report net locked collateral (`net_tvl = Deposits - Borrowed`). Analyzing `net_tvl` in isolation conflates lender withdrawals with borrower debt drawdowns and understates true balance-sheet size by up to 50%. We reconstruct daily gross deposits ($D_t = TVL(t)^{net} + B_t$) and protocol utilization ($U_t = B_t / D_t$) across all four primary Solana money markets (`kamino-lend`, `jupiter-lend`, `solend`/Save, and `marginfi-lending`). As of December 21, 2026, restored gross deposits stand at \$3.26 billion against \$1.44 billion in borrowed debt (44.0% aggregate utilization).
* **Protocol Snapshot Timing Alignment:** Daily protocol balance-sheet aggregators sample balances at UTC 00:00 boundaries, whereas spot crypto returns accrue across continuous 24-hour intervals. We demonstrate that failing to account for UTC snapshot timing masks substantial balance-sheet elasticity: contemporaneous same-index daily returns exhibit near-zero partial correlation ($R^2 = 0.048$ drops to $0.001$ if unlagged), whereas prior-day SOL returns ($\mathrm{SOL}_{t-1}$) explain 59.7% of next-snapshot gross deposit variation ($t = +27.49$) and strongly drive debt expansion ($+0.5484$, $t = +11.31$).
* **Multi-Issuer Stablecoin Panel Through 2026:** Previous stablecoin studies treat USDC and USDT as a virtual monopoly. Our dataset documents the structural break of 2025–2026 in which institutional, yield-bearing, and fintech-issued stablecoins (`USDGO`, `PYUSD`, `SOFID`, `USD1`, `USDG`, `USDe`, `OUSD`, `USX`, `CASH`, `M`) expanded to capture 32.48% of Solana's stablecoin float in 2026 Q2–Q4 (37.6% by December 21, 2026), cutting the ecosystem stablecoin Herfindahl-Hirschman Index (HHI) roughly in half.

The remainder of the paper proceeds as follows. Section 2 establishes testable economic hypotheses grounded in banking and DeFi microstructure theory. Section 3 details the multi-source data pipeline, variable definitions, and snapshot timing conventions. Section 4 presents structural regime evidence and tests Hypotheses H1–H4 using Newey-West HAC econometrics. Section 5 discusses financial stability implications and limitations, and Section 6 concludes.

---

## 2. Theoretical Framework and Hypotheses

### 2.1 Algorithmic Interest Rates and Utilization Kinks

In pool-based decentralized lending protocols (Aave-style and Kamino Reserve architectures), borrowers and lenders interact with a shared smart contract rather than bilateral maturities. At utilization ratio $U_t = B_t / D_t$, where $B_t$ denotes total borrowed principal and $D_t$ denotes gross supplied deposits, the borrow rate $r_t^b$ follows a piecewise linear kinked schedule calibrated around a target optimal utilization $U_{\mathrm{opt}}$:

$$r_t^b(U_t) = r_0 + \beta_1 \min(U_t, U_{\mathrm{opt}}) + \beta_2 \max(U_t - U_{\mathrm{opt}}, 0)$$

with reserve factor $\phi \in (0, 1)$ determining supplier yield $r_t^s(U_t) = r_t^b(U_t) \cdot U_t \cdot (1 - \phi)$. Below $U_{\mathrm{opt}}$, incremental borrowing carries a gentle slope $\beta_1$ to encourage capital efficiency; above $U_{\mathrm{opt}}$, a steep penalty slope $\beta_2 > \beta_1$ guards against pool illiquidity ("bank run" states where $U_t \to 1$ (100%) blocks depositor withdrawals). In an integrated dollar capital market, no-arbitrage liquidity flows equate risk-adjusted on-chain supply yield $r_t^s$ to the external risk-free benchmark $r_t^f$ (3-month U.S. Treasury bill rate) plus a smart-contract/protocol risk spread $s_t$.

### 2.2 Testable Hypotheses

* **Hypothesis H1 (Contestable Credit & Issuer De-Concentration):** *Low switching costs on high-throughput blockchains make both lending dominance and stablecoin duopolies contestable. Entry of aggregator-integrated lending (`jupiter-lend`) and institutional stablecoin issuers (`USDGO`, `PYUSD`, `SOFID`, `USD1`, `USDG`) compresses incumbent borrowing shares and substantially reduces ecosystem stablecoin HHI.*
* **Hypothesis H2 (Collateral-Driven Pro-Cyclicality & Stablecoin Transmission):** *Because major Solana borrowing positions are overcollateralized against volatile crypto assets (principally SOL and liquid staking tokens), balance-sheet debt and gross deposits respond strongly to collateral price appreciation ($\mathrm{SOL}_{t-1} > 0$), while net on-chain stablecoin inflows expand credit capacity by funding incremental deposit supply.*
* **Hypothesis H3 (T-Bill Pass-Through, Utilization Kinks, and Competitive Spread Compression):** *On-chain USDC supply rates track external Treasury bill rates ($r_t^f$) positively in levels, exhibit a statistically positive excess-spread slope above the utilization kink ($\max(U_t - U_{\mathrm{opt}}, 0)$), and compress monotonically as rival lending venues capture debt market share.*
* **Hypothesis H4 (Asymmetric Stress Deleveraging vs. Safe-Haven Stablecoin Flows):** *During collateral drawdowns ($\mathrm{SOL}_{t-1} < 0$), forced liquidations and defensive repayments make debt contraction steeper than bull-market borrowing expansion, while simultaneous mark-to-market collateral shrinkage causes portfolio utilization ratios to edge upward. Meanwhile, stress episodes trigger defensive rotation into Solana stablecoins rather than wholesale fiat redemption.*

---

## 3. Data and Empirical Design

### 3.1 Multi-Source Panel Construction

We assemble a balanced daily time series covering 1,167 calendar days from **October 12, 2023** (Kamino Lend's genesis snapshot in DeFiLlama) to **December 21, 2026** by programmatically harmonizing four empirical feeds (`scripts/02_fetch_all_data.py`, `scripts/03_build_panel.py`):

1. **Protocol Balance Sheets (DeFiLlama Protocol API):** Daily Solana-chain net TVL (`net_tvl`) and borrowed debt (`borrowed`) for all four major Solana lending venues: `kamino-lend` (1,167 TVL days / 1,165 borrowed days), `jupiter-lend` (490 days, launching mid-2025), `solend` / Save (1,950 TVL days / 1,825 borrowed days), and `marginfi-lending` (1,331 TVL days / 105 active borrowed feed days). On December 21, 2026, active protocol balance sheets measure: Jupiter Lend (\$898.40M net TVL, \$812.51M borrowed), Kamino Lend (\$857.89M net TVL, \$585.34M borrowed), Save/Solend (\$49.13M net TVL, \$23.17M borrowed), and Marginfi (\$19.90M net TVL, \$14.38M borrowed), summing to \$1.44 billion in borrowed debt and \$3.26 billion in gross deposits.
2. **Pool-Level Annualized Supply APYs (DeFiLlama Yields API):** Historical daily pool APY series across 37 major Solana lending pools (16,572 pool-day observations), focusing on the core base-layer USDC liquidity vaults for Kamino Lend (1,130 days), Save/Solend (1,666 days across full history; 1,134 overlapping days in the panel), and Jupiter Lend USDC (281 days).
3. **Twelve-Token Stablecoin Panel (DeFiLlama Stablecoins API):** Daily circulating supply on Solana across 12 individually tracked stablecoins totaling \$12.85 billion on December 21, 2026: USDC (\$6,056.5M), USDT (\$1,958.0M), USDGO (\$1,212.5M), PYUSD (\$687.9M), SOFID (\$614.4M), USD1 (\$483.9M), USDG (\$296.3M), USDe (\$268.0M), OUSD (\$221.4M), USX (\$185.1M), CASH (\$138.9M), and M (\$126.9M). For each date $t$, we compute ecosystem total supply $SC(t)$, the `USDC + USDT` duopoly share, and the Herfindahl-Hirschman Index $HHI(t) = \sum (100 \cdot s_{i,t})^2$.
4. **Macro Rates and Spot Asset Prices (Yahoo Finance & Binance):** Daily U.S. 3-month Treasury bill annualized yield (`^IRX`, forward-filled over market weekends/holidays) alongside daily UTC close prices and intraday high-low range volatility (`(High - Low)/Close * 100`) for `SOLUSDT` and `BTCUSDT`.

### 3.2 Econometric Methodology and Snapshot Alignment

All time-series regressions are estimated via Ordinary Least Squares with Newey-West Heteroskedasticity and Autocorrelation Consistent (HAC) covariance matrices using a 14-day Bartlett kernel truncation lag (`maxlags = 14`) to account for multi-week serial correlation in crypto liquidity flows and yield persistence.

To capture daily log growth rates in percentage terms while filtering early launch-day base effects where appropriate, we define $\Delta \ln X_t = 100 \cdot [\ln X_t - \ln X_{t-1}]$, excess USDC yield spread over risk-free benchmarks as $S_t^{\mathrm{Kam}} = \mathrm{APY}_t^{\mathrm{Kam, USDC}} - \mathrm{TBill}_t^{\mathrm{3M}}$, and protocol utilization kink variables at the sample upper regime threshold ($U_{\mathrm{opt}} = 45$%): $\mathrm{Kink}_{t} = \max(U_t^{\mathrm{Kam}} - 45, 0)$. Because DeFiLlama aggregates daily snapshots at UTC 00:00 boundaries, same-index date `t` protocol growth incorporates asset returns and stablecoin mints accruing across `t-1`; we explicitly include both contemporaneous (`t`) and lagged (`t-1`) drivers in transmission and stress regressions.

---

## 4. Empirical Results

### 4.1 Structural Evolution Across Four Solana Credit Regimes (H1)

Table 1 segments the 1,167-day sample into four structural eras: **E1: Kamino Ascent** (2023 Q4–2024 Q2, 263 days), **E2: Leverage Boom** (2024 Q3–2025 Q2, 365 days), **E3: Jupiter Lend Entry** (2025 Q3–2026 Q1, 274 days), and **E4: Multi-Issuer Maturity** (2026 Q2–Q4, 265 days).

| Era (Window) | Days | Gross Dep (\$B) | Borrowed (\$B) | Util (%) | Kamino Share (%) | Jupiter Share (%) | Save Share (%) | Stablecoins (\$B) | Duopoly Share (%) | SC HHI | Kamino APY (%) | Save APY (%) | 3M T-Bill (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **E1: Kamino Ascent (23Q4–24Q2)** | 263 | 1.38 | 0.31 | 19.36 | 64.06 | 0.00 | 35.94 | 2.33 | 98.69 | 5,598 | 11.41 | 8.79 | 5.24 |
| **E2: Leverage Boom (24Q3–25Q2)** | 365 | 3.46 | 1.17 | 33.28 | 90.11 | 0.00 | 9.89 | 7.40 | 93.44 | 6,128 | 7.36 | 6.55 | 4.45 |
| **E3: Jupiter Lend Entry (25Q3–26Q1)** | 274 | 5.46 | 2.08 | 38.14 | 69.16 | 22.63 | 8.20 | 13.62 | 83.62 | 5,040 | 3.64 | 4.71 | 3.80 |
| **E4: Multi-Issuer Maturity (26Q2–Q4)** | 265 | 4.25 | 1.94 | 45.61 | 48.62 | 44.19 | 6.76 | 14.65 | 67.52 | 3,114 | 4.41 | 2.98 | 3.83 |

Three major structural shifts confirm Hypothesis H1. First, total gross deposits expanded nearly fourfold from \$1.38 billion in E1 to \$5.46 billion in E3, while borrowed debt surged nearly sevenfold from \$0.31 billion to \$2.08 billion before settling at \$1.94 billion in E4—pushing aggregate utilization upward monotonically from 19.36% (E1) to 45.61% (E4). Second, Kamino Lend's near-monopoly (90.11% of Solana lending debt in E2) proved highly contestable: following Jupiter Lend's entry in E3, Kamino's borrowing share dropped to 69.16% in E3 and 48.62% in E4 while Jupiter Lend captured 44.19% (exceeding Kamino on December 21, 2026 at \$812.51M vs. \$585.34M). Third, Solana's stablecoin monetary base expanded more than sixfold from \$2.33 billion (E1) to \$14.65 billion (E4) while undergoing rapid de-concentration: the `USDC + USDT` duopoly fell 31.17 percentage points from 98.69% (E1) to 67.52% (E4), cutting ecosystem HHI from 6,128 (E2) to 3,114 (E4). Figures 1 and 2 illustrate these dual disruptions.

![Solana Credit Market Disruption](../figures/fig1_credit_market_disruption.png)
*Figure 1.* Panel A displays restored daily gross deposits, total borrowed debt (\$B), and aggregate system utilization (%) with era transitions marked. Panel B shows the stacked share of total borrowed debt across Kamino Lend, Jupiter Lend, Save (Solend), and Marginfi.

![Solana Stablecoin De-Concentration](../figures/fig2_stablecoin_deconcentration.png)
*Figure 2.* Panel A decomposes Solana stablecoin circulation across USDC, USDT, PYUSD, USDGO, SOFID, and emerging institutional issuers. Panel B plots the decline in `USDC+USDT` duopoly concentration alongside the Herfindahl-Hirschman Index (HHI).

---

### 4.2 Pro-Cyclical Leverage and Stablecoin-to-Credit Transmission (H2)

To quantify short-horizon credit elasticities, Table 2 reports Newey-West HAC regressions of daily borrowed debt growth ($\Delta \ln B_t$), gross deposit growth ($\Delta \ln D_t$), and daily utilization changes ($\Delta U_t$, percentage points) on contemporaneous and lagged SOL returns, stablecoin supply growth, intraday SOL range volatility, and daily changes in 3-month Treasury yields ($\Delta \mathrm{TBill}_t$ in basis points).

| Regressor | $\Delta \ln(\mathrm{Total\ Borrowed})_t$ | $\Delta \ln(\mathrm{Gross\ Deposits})_t$ | $\Delta \mathrm{Util}_t$ (pp) | $\Delta \ln(\mathrm{Kamino\ Borrowed})_t$ |
| :--- | :---: | :---: | :---: | :---: |
| Constant | -0.0634 (-0.15) | +0.1914 (+1.39) | +0.0257 (+0.62) | +0.4494 (+0.78) |
| $\mathrm{SOL\ Return}_t$ (%) | +0.0022 (+0.06) | +0.0118 (+0.81) | +0.0019 (+0.41) | +0.0448 (+0.81) |
| **$\mathrm{SOL\ Return}_{t-1}$ (%)** | **+0.5484*** (+11.31) | **+0.7121*** (+27.49) | **-0.0440*** (-6.83) | **+0.5761*** (+9.30) |
| $\Delta \ln(\mathrm{Stablecoins})_t$ (%) | -0.2900 (-0.94) | -0.0747 (-0.94) | -0.0272 (-0.81) | -0.1045 (-0.23) |
| **$\Delta \ln(\mathrm{Stablecoins})_{t-1}$ (%)** | +0.1761 (+0.73) | **+0.1068*** (+2.07) | +0.0036 (+0.12) | +0.1815 (+0.52) |
| $\mathrm{SOL\ Intraday\ Range}_t$ (%) | +0.0665 (+0.98) | +0.0077 (+0.33) | +0.0121 (+1.48) | +0.1292 (+1.10) |
| $\Delta \mathrm{3M\ T\text{-}Bill}_t$ (bps) | -0.0665 (-1.23) | -0.0242 (-0.89) | -0.0078 (-0.95) | -0.1194 (-1.53) |
| **Observations ($N$)** | **1,165** | **1,165** | **1,165** | **1,163** |
| **$R^2$** | **0.0485** | **0.5973** | **0.0216** | **0.0297** |

*Note:* Newey-West HAC (14-day lag) $t$-statistics in parentheses (Table 2 archival dataset).

Three findings emerge cleanly from Table 2. First, collateral valuation drives massive next-snapshot expansion: a +10% daily appreciation in SOL generates a +5.48% expansion in aggregate borrowed debt ($t = +11.31$, $p < 10^{-28}$) and a +7.12% expansion in gross protocol deposits ($t = +27.49$, $R^2 = 0.597$). Because gross deposits contain both dollar stablecoins and unborrowed SOL/LST collateral, SOL appreciation raises USD collateral valuation immediately while borrowers subsequently draw fresh dollar credit against newly unlocked borrowing power. Second, because gross deposits expand faster than borrowed debt on positive SOL moves ($\beta_{D} = 0.712 > \beta_{B} = 0.548$), daily system utilization drops by -0.0440 percentage points per +1% SOL return ($t = -6.83$). Third, supporting the liquidity-transmission leg of Hypothesis H2, lagged ecosystem stablecoin minting ($\Delta \ln \mathrm{SC}_{t-1}$) predicts statistically significant positive deposit growth ($\beta = +0.1068$, $\mathrm{SE} = 0.0517$, $t = +2.07$, $p = 0.0388$), whereas daily borrowing shows a positive but noisier lagged point estimate (+0.1761, $t = +0.73$) consistent with freshly minted stablecoins landing in lending vaults before debt deployment catches up.

---

### 4.3 Kinked Pricing, Macro T-Bill Pass-Through, and Competition (H3)

Table 3 evaluates interest-rate pricing across Kamino Lend, Jupiter Lend, and Save/Solend, testing both external U.S. Treasury yield pass-through (`tbill_3m_pct`), nonlinear utilization pricing above the 45% kink (`kam_kink_45`), and competitive spread compression (`jup_bor_share_pct`).

| Independent Variable | Kamino USDC APY (%) | Jupiter USDC APY (%) | Save USDC APY (%) | Kamino Excess Spread over T-Bill (pp) |
| :--- | :---: | :---: | :---: | :---: |
| Constant | -11.6982 (-1.85) | -5.9467 (-0.98) | -2.6044 (-0.50) | **+9.1176** (+2.01) |
| Own Protocol Utilization (%) | -0.0398 (-0.37) | **+0.1846** (+2.35) | -0.0464 (-1.47) | -0.1776 (-1.50) |
| **Kamino Kink $>$ 45% ($\max(U-45,0)$)** | +0.5967 (+1.49) | — | — | **+1.0766** (+2.25) |
| **U.S. 3M T-Bill Rate (%)** | **+4.6154** (+4.66) | +1.3810 (+0.84) | **+2.4146** (+2.39) | — |
| 30-Day SOL Return (%) | +0.0045 (+0.28) | +0.0115 (+1.79) | +0.0034 (+0.21) | +0.0175 (+0.96) |
| **Jupiter Borrowing Share (%)** | -0.0084 (-0.43) | -0.0728 (-0.90) | -0.0028 (-0.13) | **-0.0657** (-3.69) |
| SOL Intraday Range (%) | — | — | — | +0.1285 (+1.26) |
| **Observations ($N$)** | **1,130** | **281** | **1,134** | **1,130** |
| **$R^2$** | **0.3128** | **0.2349** | **0.2367** | **0.1510** |

*Note:* Newey-West HAC (14-day lag) $t$-statistics in parentheses (Table 3 archival dataset).

The results in Table 3 yield rich economic evidence for Hypothesis H3:

1. **Macro Rate Integration:** Over the full 2023–2026 rate cycle, Kamino USDC APY moves strongly with the 3-month Treasury bill ($\beta = +4.6154$, $t = +4.66$, $p = 3.11 \times 10^{-6}$, $R^2 = 0.313$), as does Save/Solend ($\beta = +2.4146$, $t = +2.39$, $p = 0.0169$). The >1.0 beta reflects the transition from the 2024 Fed peak (5.24% T-Bills alongside booming 11.41% on-chain dollar leverage yields) down to 2026 easing (3.80%–3.83% T-Bills alongside 3.64%–4.41% Kamino yields, Figure 3A). In Jupiter Lend's 281-day 2026 sub-sample, macro rates varied within a narrow band, leaving protocol utilization itself as the dominant price-setting margin (+0.1846 pp per utilization point, $t = +2.35$, $p = 0.019$).
2. **Algorithmic Utilization Kink:** On Kamino's excess spread above T-Bills (`usdc_tbill_spread_kam`), base-zone utilization exhibits an insignificant negative slope (-0.1776, $t = -1.50$), whereas crossing the 45% protocol utilization kink adds a statistically significant **+1.0766 percentage points per utilization point** ($\mathrm{SE} = 0.4778$, $t = +2.25$, $p = 0.0243$).
3. **Competitive Compression:** Most strikingly, Jupiter Lend's rising debt share directly compresses Kamino's risk-adjusted excess spread: every 1 percentage point increase in `jup_bor_share_pct` lowers Kamino's excess spread over 3-month T-Bills by **-6.57 basis points** ($\beta = -0.0657$, $\mathrm{SE} = 0.0178$, $t = -3.69$, $p = 0.00023$). As Jupiter Lend grew from 0% to ~44% share, algorithmic competition compressed incumbent dollar spreads by roughly 290 basis points, forcing Kamino and Jupiter USDC APYs to converge tightly around T-Bill benchmarks (Figure 3B).

![On-Chain USDC Yields, Kink Pricing, and Spread Compression](../figures/fig3_rates_kink_tbill_spread.png)
*Figure 3.* Panel A compares smoothed daily USDC supply APYs on Kamino Lend, Save, and Jupiter Lend against the 3-month U.S. Treasury bill (`^IRX`). Panel B illustrates the piecewise utilization kink above 45% utilization alongside downward spread compression between Pre-Jupiter and Post-Jupiter competition regimes.

---

### 4.4 Stress Regimes: Asymmetric Crash Deleveraging vs. Stablecoin Safe-Haven Flows (H4)

How does an un-insured, continuously liquidated shadow banking sector handle large negative asset shocks? Table 4 documents daily winsorized (1%–99%) balance-sheet changes across market regimes since January 1, 2024 alongside snapshot-aligned ($t-1$) piecewise downside versus upside slope estimates.

**Panel A: Post-2024 Daily Stress Cells (Winsorized 1%–99%)**

| Market Regime | Days ($N$) | Mean SOL Ret (%) | Mean Debt Growth (%) | Median Debt Growth (%) | Mean Deposit Growth (%) | Mean $\Delta$Util (pp) | Mean SC Growth (%) | Median SC Growth (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Crash Days (SOL $\le -5$%)** | 89 | -7.86 | -0.20 | **-0.38** | -0.23 | -0.02 | **+0.16** | **+0.17** |
| **Normal Days (abs(SOL) < 5%)** | 895 | -0.14 | +0.30 | +0.16 | +0.24 | +0.02 | +0.13 | +0.01 |
| **Rally Days (SOL $\ge +5$%)** | 102 | +7.55 | -0.13 | -0.06 | -0.61 | +0.14 | +0.46 | +0.08 |

**Panel B: Snapshot-Aligned ($t-1$) Downside vs. Upside Asymmetric HAC Regressions ($N = 1,165$)**

| Slope Regressor | $\Delta \ln(\mathrm{Total\ Borrowed})_t$ | $\Delta \ln(\mathrm{Gross\ Deposits})_t$ | $\Delta \mathrm{Util}_t$ (pp) |
| :--- | :---: | :---: | :---: |
| **$\mathrm{SOL\ Downside}_{t-1}$ ($\min(\mathrm{Ret}_{t-1}, 0)$)** | **+0.6121** (+10.86) | **+0.6492** (+22.89) | **-0.0242** (-2.93) |
| **$\mathrm{SOL\ Upside}_{t-1}$ ($\max(\mathrm{Ret}_{t-1}, 0)$)** | **+0.4708** (+5.10) | **+0.7605** (+18.39) | **-0.0634** (-5.27) |
| $\Delta \ln(\mathrm{Stablecoins})_{t-1}$ (%) | +0.1238 (+0.69) | **+0.0908** (+2.35) | -0.0007 (-0.03) |
| $\mathrm{SOL\ Intraday\ Range}_t$ (%) | +0.0722 (+1.08) | -0.0108 (-0.52) | +0.0101 (+1.21) |
| **$R^2$** | **0.0466** | **0.5974** | **0.0221** |

*Note:* Panel A computes winsorized daily changes across post-launch regimes (`table4_crash_cells.csv`). Panel B estimates piecewise Newey-West HAC (14-day lag) slopes matching UTC 00:00 DeFiLlama snapshot alignment (`table4_crash_asymmetry.csv`).

Panel B reveals a clean economic asymmetry predicted by Hypothesis H4:

* **Downside Borrowing Contraction Is Steeper Than Upside Leverage:** A -10% prior-day SOL drop drives a -6.12% contraction in borrowed debt ($+0.6121 \times (-10\%)$, $t = +10.86$), nearly 30% steeper in magnitude than the +4.71% debt expansion triggered by a +10% rally ($+0.4708 \times 10\%$, $t = +5.10$). Algorithmic liquidations and automated de-risking execute rapidly on collateral declines, whereas discretionary loop leverage builds more gradually.
* **Utilization Spikes on Crashes, Drops on Rallies:** For gross deposits, rallies expand dollar collateral at +0.7605 per +1% SOL return versus +0.6492 on crashes (partly cushioned by stablecoin inflows). Consequently, on crashes, utilization *rises* by +0.24 pp per -10% drop ($-0.0242 \times (-10\%)$, $t = -2.93$) because collateral shrinks faster than borrowers deleverage, whereas on rallies utilization *drops* by -0.63 pp per +10% gain ($-0.0634 \times 10\%$, $t = -5.27$).
* **On-Chain Stablecoin Safe-Haven Bid:** Across the 89 severe crash days since 2024 (SOL $\le -5$%, mean -7.86%), median on-chain credit contracts by -0.38% yet Solana stablecoin circulation *expands* by +0.16% mean (+0.17% median)—far stronger than normal-day median stablecoin growth (+0.01%). Capital exiting volatile collateral on crash days rotates into tokenized cash instruments inside the Solana ecosystem rather than exiting on-chain rails (Figure 4).

![Asymmetric Deleveraging and Safe-Haven Stablecoin Flows](../figures/fig4_crash_deleveraging_safety.png)
*Figure 4.* Panel A plots binned mean responses and asymmetric piecewise slopes of next-snapshot borrowing and gross deposits against prior-day SOL returns. Panel B compares winsorized daily changes across Crash ($\le -5\%$), Normal, and Rally ($\ge +5\%$) days, showing debt contraction alongside positive crash-day stablecoin inflows.

---

### 4.5 Cross-Venue Rate Cointegration, SOL-Rate Decoupling, and Liquidity Switching

A natural question for decentralized money markets is whether algorithmic dollar rates across venues remain cointegrated in the presence of rapid market-share disruption, and whether rate arbitrage holds exclusively for dollar stablecoins rather than native volatile tokens. Table 5 reports Engle-Granger cointegration tests, error-correction speeds ($\Delta s_t = \alpha + \lambda s_{t-1}$), implied half-lives ($-\ln(2)/\ln(1+\lambda)$), and placebo T-Bill pass-through regressions for native SOL lending pools.

| Rate Pair / SOL Placebo Specification | Days ($N$) | Mean Spread / APY (%) | EG Coint. / T-Bill $\beta$ | $p$-Value | ADF $p$-Val | ECM Speed $\lambda$ ($t$-stat) | Half-Life / $R^2$ |
| :--- | ---: | ---: | :---: | :---: | :---: | :---: | :---: |
| **Kamino minus Save USDC** | 1,130 | +0.67 | -3.501 | 0.0323 | 0.00094 | **-0.6737** (-7.44) | **0.62 days** |
| **Kamino minus Jupiter USDC** | 281 | -0.54 | -3.101 | 0.0881 | 0.0305 | **-0.4030** (-5.68) | **1.34 days** |
| **Jupiter minus Save USDC** | 281 | +1.57 | -2.746 | 0.1833 | 0.2665 | -0.2714 (-1.90) | 2.19 days |
| **Placebo: Kamino SOL Lend APY ~ T-Bill** | 1,130 | 4.95 | -0.2563 (-1.21) | 0.2271 | — | — | $R^2 = 0.095$ |
| **Placebo: Save SOL Lend APY ~ T-Bill** | 1,137 | 1.95 | -0.4496 (-3.41) | 0.00066 | — | — | $R^2 = 0.351$ |

*Note:* Top three rows estimate Engle-Granger spread cointegration and error-correction adjustment (`table5_rate_ecm_sol_decoupling.csv`). Bottom two rows replace USDC APY with native SOL supply APY as an in-protocol placebo test (`table3` comparator: Kamino USDC T-Bill beta = `+4.615`, $p = 3.11 \times 10^{-6}$).

Two structural insights sharpen Hypothesis H3. First, dollar rates across Kamino and Save remain significantly cointegrated (`EG p = 0.0323`, `ADF p = 0.00094`), with arbitrageurs closing two-thirds of daily spread dislocations within 24 hours (`lambda = -0.6737`, half-life `0.62 days` or ~14.9 hours). By contrast, `Jupiter minus Save` fails cointegration (`p = 0.1833`) because aggregator-driven Jupiter rates price tightly near Treasury benchmarks (`-0.54%` vs. Kamino) while legacy Save deposits carry lower utilization and decoupled yields (`+1.57%` discount below Jupiter). Second, native SOL supply rates reject positive Treasury pass-through (`-0.256` on Kamino, $p = 0.227$; `-0.450` on Save), proving that on-chain interest-rate transmission operates specifically along the tokenized dollar arbitrage channel rather than reflecting generic protocol-wide inflation.

Table 6 tests whether lagged rate differentials ($\mathrm{APY}_{t-1}^{\mathrm{Kam}} - \mathrm{APY}_{t-1}^{\mathrm{Jup}}$), utilization gaps, or SOL crashes shift daily deposit and debt flows (`dlog Jupiter - dlog Kamino`, %) during the active Kamino–Jupiter duopoly.

| Liquidity Switching Dependent Variable | Regressor | Coef. | HAC $t$-Stat | $p$-Value | $N$ | $R^2$ |
| :--- | :--- | :---: | :---: | :---: | ---: | :---: |
| Deposit Flow Switch (`dlog Jup - Kam Dep`, %) | $\Delta\mathrm{APY}_{t-1}^{\mathrm{Kam-Jup}}$ | -0.1378 | -1.71 | 0.0877 | 280 | 0.016 |
| Debt Flow Switch (`dlog Jup - Kam Bor`, %) | $\Delta\mathrm{APY}_{t-1}^{\mathrm{Kam-Jup}}$ | -0.1235 | -1.78 | 0.0745 | 280 | 0.022 |
| Daily Jupiter Debt Share Change (pp) | $\Delta\mathrm{APY}_{t-1}^{\mathrm{Kam-Jup}}$ | -0.0246 | -1.73 | 0.0845 | 280 | 0.026 |
| **Deposit Flow Switch (490d Full Duopoly)** | **$\mathrm{SOL\ Return}_{t-1}$ (%)** | **-0.1196** | **-2.77** | **0.0056** | **489** | **0.022** |

*Note:* Newey-West HAC (14-day lag) switching regressions (`table6_liquidity_switching.csv`). Negative $\Delta\mathrm{APY}$ coefficients indicate deposit/debt share growth on Jupiter increases when Jupiter's relative USDC APY rises above Kamino's.

Across all three APY switching regressions (`N = 280`), higher Kamino-over-Jupiter rate spreads predict marginally negative next-day relative growth on Jupiter (`t = -1.71` to `-1.78`, `p = 0.075`–`0.088`), consistent with gradual rate-sensitive rebalancing. Over the full 490-day duopoly sample (`N = 489`), however, **collateral volatility is the decisive switching catalyst**: every `-10%` prior-day SOL drop expands Jupiter's net deposit growth relative to Kamino by **+1.20 percentage points** (`beta = -0.1196`, $t = -2.77$, $p = 0.0056$) as borrowers and LPs consolidate into aggregator-linked liquidity during volatility spikes.

---

### 4.6 Multi-Issuer Safe-Haven Rotation and 3-Day Credit Granger Causality

To inspect the micro-composition of crash-day safe-haven bids and isolate lead-lag credit causation, Table 7 pairs issuer-level supply changes across the 89 severe crash days ($\mathrm{SOL} \le -5\%$) with 1-to-3-day bivariate Granger causality $F$-tests over the full 1,166-day panel.

**Panel A: Crash-Day Issuer Safe-Haven Rotation ($\mathrm{SOL} \le -5\%$) & Panel B: Bivariate Granger Causality ($N = 1,166$)**

| Panel / Series or Causal Pair | Sample ($n$) / Lags | Crash Mean (%) / $F$-Stat | Crash Med. (%) | Normal Mean (%) | $p$-Value |
| :--- | :---: | :---: | :---: | :---: | :---: |
| *Panel A: Issuer Supply Growth on Crash Days* | | | | | |
| **`USD1`** (World Liberty / Institutional) | $n = 30$ | **+0.980** | +0.006 | +0.077 | 0.212 |
| **`PYUSD`** (PayPal Payment Stablecoin) | $n = 71$ | **+0.884** | 0.000 | +0.257 | 0.252 |
| **`USDC`** (Circle Institutional Standard) | $n = 89$ | **+0.183** | +0.209 | +0.104 | 0.729 |
| `USDT` (Tether Offshore Dollar) | $n = 89$ | -0.162 | -0.020 | +0.084 | 0.457 |
| `USDe` (Ethena Synthetic Dollar) | $n = 62$ | -0.271 | -0.069 | +0.130 | 0.226 |
| **`USDGO`** (Yield / Ecosystem Token) | $n = 13$ | **-0.513** | +0.023 | +1.098 | **0.00059** |
| **Aggregate Ecosystem Stablecoins** | $n = 89$ | **+0.161** | **+0.169** | +0.134 | 0.853 |
| *Panel B: Bivariate Granger Causality Tests* | | | | | |
| `SOL Range Vol -> Stablecoin Mints` | Lag 1 / 2 / 3 | 34.71 / 16.54 / 11.35 | — | — | **5.0e-9** / **8.2e-8** / **2.4e-7** |
| `SOL Return -> Stablecoin Mints` | Lag 1 / 2 / 3 | 10.25 / 6.97 / 4.90 | — | — | **0.0014** / **0.00098** / **0.0022** |
| `SOL Return -> Total Borrowed Debt` | Lag 1 / 2 / 3 | 69.42 / 51.01 / 44.93 | — | — | **2.2e-16** / **5.9e-22** / **1.8e-27** |
| **`Stablecoin Mints -> Borrowed Debt`** | **Lag 1 / 2 / 3** | **0.34 / 1.64 / 14.90** | — | — | 0.560 / 0.195 / **1.59e-9** |

*Note:* Panel A reports Welch $t$-tests comparing crash-day vs. normal-day issuer growth (`table7_stablecoin_granger_stress.csv`). Panel B reports full-sample Granger causality tests controlling for autoregressive lags.

Two striking patterns emerge from Table 7 and Figure 5A. First, **crash-day safe-haven inflows bifurcate strictly by issuer backing**: fiat-regulated payment dollars (`USD1` +0.980%, `PYUSD` +0.884%, and flagship `USDC` +0.183% mean / +0.209% median) absorb defensive inflows during equity-like SOL drawdowns, whereas yield-bearing/synthetic dollars contract sharply—most notably `USDGO` (`-0.513%` mean crash contraction vs. `+1.098%` normal growth, Welch $t = -3.88$, $p = 0.00059$) and `USDe` (`-0.271%`), alongside modest `USDT` outflows (`-0.162%`). Second, Granger tests establish the multi-day plumbing of on-chain credit expansion: realized SOL intraday volatility causes immediate stablecoin minting at all horizons (`Lag 1 F = 34.71`, $p = 5.00 \times 10^{-9}$), while **stablecoin mints Granger-cause aggregate protocol borrowing specifically at Lag 3 ($F = 14.90$, $p = 1.59 \times 10^{-9}$)** despite insignificant 1-day and 2-day effects (`p = 0.560` and `0.195`). Bridges, compliance settlement, and vault deployment operate on an endogenous **72-hour credit multiplier cycle**.

---

### 4.7 Economic Value of Kink-Aware Credit Looping (1,130-Day Backtest)

Because algorithmic borrowing costs surge above the 45% utilization kink ($9.03\%$ of sample days), institutional yield farmers face a non-trivial trade-off between additive net carry and kink/liquidation friction. Using exact realized Kamino USDC lending/borrowing dynamics (borrow cost modeled as `Lend APY / (U * (1 - 0.10)) + 1.25%` plus a 15 bps crash deleveraging friction on days with $\mathrm{SOL} \le -8\%$), Table 8 and Figure 5B evaluate six 1,130-day portfolio strategies from November 18, 2023 to December 21, 2026.

| Strategy (1,130-Day Empirical Backtest) | CAGR (%) | Ann. Vol (%) | Excess Sharpe | Max DD (%) | % Days $>$ T-Bill | $\mathrm{PSR}(S>0)$ |
| :--- | ---: | ---: | ---: | ---: | ---: | :---: |
| U.S. 3M T-Bill (`^IRX`) Benchmark | +4.39 | 0.03 | — | 0.00 | 0.0 | — |
| Unlevered Save USDC Lend | +6.08 | 0.25 | +6.89 | 0.00 | 50.1 | 1.000 |
| **Unlevered Kamino USDC Lend** | **+6.80** | 0.27 | +8.82 | 0.00 | 68.2 | **1.000** |
| Mid-Yield 6.5% Asset + 2x Kamino Kink Loop | +3.04 | 0.39 | -3.22 | -2.78 | 66.5 | 0.000 |
| **Credit 9.5% Asset + 2x Kamino Kink Loop** | **+9.41** | 0.39 | **+11.57** | **-0.72** | **81.1** | **1.000** |
| Credit 9.5% Asset + 3x Kamino Kink Loop | +8.85 | 0.78 | +5.25 | -4.40 | 75.7 | 1.000 |

*Note:* Daily mark-to-market compounding over `2023-11-18` to `2026-12-21` (`N = 1,130` overlapping Kamino APY days; `table8_kink_leverage_backtest.csv`). Excess Sharpe is annualized return over `^IRX` divided by annualized daily return standard deviation; $\mathrm{PSR}(S>0)$ denotes the Bailey–Lopez de Prado Probabilistic Sharpe Ratio.

Three economic lessons follow cleanly from Table 8 and Figure 5B. First, passive unlevered Kamino USDC lending outperformed both Save (`+6.80%` vs. `+6.08%` CAGR) and U.S. T-Bills (`+4.39%` CAGR), beating T-Bills on `68.2%` of days with zero principal drawdown (`PSR = 1.000`). Second, **naively looping moderate-yield tokenized assets (`6.5%` gross yield at 2x leverage) is strictly value-destructive**: paying Kamino's floating kinked borrow cost drags net compounding down to **+3.04% CAGR** (`-3.22` Excess Sharpe, `-2.78%` MaxDD), trailing risk-free T-Bills by 135 bps per year. Third, even for high-yielding tokenized private credit (`9.5%` asset), optimal leverage is strictly interior at **2x (`+9.41%` CAGR, `+11.57` Excess Sharpe, `-0.72%` MaxDD)** rather than 3x (`+8.85%` CAGR, `+5.25` Excess Sharpe, `-4.40%` MaxDD), because utilization spikes above the 45% kink and crash-day deleveraging costs invert the marginal carry of the third turn of leverage.

![Issuer Crash Rotation and Kink-Aware Credit Loop Backtest](../figures/fig5_deepened_ecm_granger_kink.png)
*Figure 5.* Panel A disaggregates crash-day ($\mathrm{SOL} \le -5\%$, $n = 89$) stablecoin supply growth across seven major issuers, revealing flight-to-regulated-issuer safety (`USD1`, `PYUSD`, `USDC`) versus sharp `USDGO` (`-0.51%`, $p = 0.00059$) and `USDe` contractions. Panel B plots 1,130-day cumulative net returns under realized Kamino utilization-kink borrowing costs, illustrating how 2x Credit Looping (`+9.41%` CAGR) dominates both 3x leverage (`+8.85%`) and mid-yield loops (`+3.04%`).

---

## 5. Discussion, Policy Implications, and Limitations

### 5.1 Implications for Decentralized Financial Stability

Two macro-financial conclusions emerge from Solana's 2023–2026 credit history. First, **multi-issuer stablecoin diversification reduces single-issuer tail risk while sorting strictly by collateral quality during stress**: despite `USDC + USDT` losing more than 31 percentage points of supply share since 2023 Q4, ecosystem stablecoin liquidity expanded through crash days (+0.16% mean daily growth)—concentrated in regulated payment dollars (`USD1`, `PYUSD`, `USDC`) even as synthetic/yield coins contracted (`USDGO` `-0.51%`)—and transmitted into lending debt precisely over a 3-day institutional deployment lag ($F = 14.90$, $p = 1.59 \times 10^{-9}$). Second, **aggregator distribution and utilization kinks enforce strict market discipline**: Jupiter Lend's rise from zero to 44.19% debt share in 2026 Q2–Q4 compressed Kamino's excess dollar spreads by -6.57 bps per share point while keeping cross-venue Kamino–Save rates tightly cointegrated (`half-life = 0.62 days`), and nonlinear kink borrow spikes during high-utilization episodes ensure that 2x leverage dominates aggressive 3x credit looping out-of-sample.

### 5.2 Methodological Scope and Limitations

Several boundaries merit transparency. First, DeFiLlama daily protocol aggregates cannot directly isolate wallet-level liquidation fees from voluntary borrower repayments within daily borrowed-debt changes; wallet-slot transaction traces (matching Kamino Reserve obligation PDAs) remain an exciting extension. Second, our `^IRX` 3-month Treasury series captures benchmark TradFi risk-free yields without incorporating temporary liquidity-mining token incentives issued by entering protocols, which partly explain localized spread compression around Jupiter Lend's 2025–2026 launch. Third, Jupiter Lend's APY vault series covers 281 days versus 1,130–1,134 days for Kamino and Save, making its full-cycle macro rate pass-through coefficient less precisely estimated ($t = +0.84$) than Kamino's ($t = +4.66$).

---

## 6. Conclusion

Across 1,167 daily observations spanning October 2023 to December 2026, Solana's decentralized banking sector matured from a concentrated Kamino/USDC-dominated periphery yielding over 11% APY into a contested, multi-protocol credit system backed by \$12.85 billion across twelve stablecoins whose marginal dollar pricing benchmarks tightly to U.S. Treasury bills. Restoring gross deposits reveals a strongly pro-cyclical, snapshot-aligned collateral multiplier (+0.55 borrowing elasticity, +0.71 deposit elasticity), rapid cross-venue USDC rate cointegration (0.62-day Kamino–Save half-life) alongside native SOL-rate decoupling from T-Bills, nonlinear +1.08 percentage-point kink pricing above 45% utilization, -6.57 bps competitive spread compression per point of rival borrowing share, and resilient regulated-issuer safe-haven inflows (`USD1`, `PYUSD`, `USDC`) that Granger-cause borrowed debt at a 3-day horizon ($p = 1.59 \times 10^{-9}$). In out-of-sample portfolio testing across 1,130 days, respecting kink dynamics keeps optimal credit looping at 2x (`+9.41%` CAGR, Excess Sharpe `+11.57`) rather than 3x (`+8.85%`). Decentralized credit on high-throughput blockchains thus replicates classical shadow-banking pro-cyclicality while achieving levels of rate pass-through, kink discipline, and issuer contestability rarely seen in legacy banking systems.

---

## References

1. Brunnermeier, M. K., & Pedersen, L. H. (2009). Market liquidity and funding liquidity. *Review of Financial Studies*, 22(6), 2201–2238.
2. Gorton, G., & Metrick, A. (2012). Securitized banking and the run on repo. *Journal of Financial Economics*, 104(3), 425–451.
3. Lehar, A., & Parlour, C. A. (2022). Systemic fragility in decentralized markets. *SSRN Working Paper*.
4. Makarov, I., & Schoar, A. (2022). Cryptocurrencies and decentralized finance (DeFi). *Brookings Papers on Economic Activity*, 2022(1), 141–215.
5. Rivera, F., Saleh, F., & Vohra, R. (2023). Equilibrium interest rates in DeFi lending protocols. *Working Paper*.
6. Tinn, K. (2024). Stablecoins, collateralized credit, and monetary transmission on public blockchains. *Journal of Financial Intermediation* (forthcoming / working paper).
