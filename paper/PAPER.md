# On-Chain Banking Without Central Banks: Credit Utilization Kinks, Competition, and Multi-Issuer Stablecoin Transmission on Solana

**Dr. Tsz Leung Lam**  
*Independent Researcher, Hong Kong*  
*Repository:* [https://github.com/jlam000/solana-credit-stablecoins](https://github.com/jlam000/solana-credit-stablecoins)  
*JEL Classification:* G21, G23, E43, E51  
*Date:* December 21, 2026

---

## Abstract

We analyze 1,167 consecutive daily observations (October 12, 2023 through December 21, 2026) of Solana's on-chain credit markets—aggregating Kamino Lend, Jupiter Lend, Save (formerly Solend), and Marginfi—together with twelve circulating stablecoins totaling \$12.85 billion and U.S. 3-month Treasury bill yields (`^IRX`). Constructing a unified gross-deposit accounting panel that restores borrowed liabilities excluded from standard DeFi TVL figures, we document four empirical regularities of decentralized shadow banking. First, Solana credit exhibits rapid entry-driven disruption: after peaking at a 90.11% debt market share during the 2024–2025 leverage expansion, Kamino Lend's share declined to 48.62% in 2026 Q2–Q4 as Jupiter Lend scaled to 44.19% of system borrowing (\$812.51 million on December 21, 2026). Concurrently, stablecoin circulation expanded from \$2.33 billion to \$14.65 billion while the USDC+USDT duopoly share fell from 98.69% to 67.52% (HHI falling from 6,128 to 3,114) amid institutional issuers led by USDGO (\$1.21 billion), PYUSD (\$687.9 million), SOFID (\$614.4 million), and USD1 (\$483.9 million). Second, on-chain leverage displays sharp collateral-valuation pro-cyclicality and snapshot-aligned transmission: a 10% prior-day SOL return predicts a +5.48% expansion in total borrowed debt ($t = +11.31$) and a +7.12% expansion in gross deposits ($t = +27.49$, $R^2 = 0.597$), while prior-day stablecoin inflows significantly expand gross deposits (+0.1068, $t = +2.07$, $p = 0.039$). Third, on-chain stablecoin lending rates embed traditional macro benchmarks and kinked utilization pricing while compressing under competition: Kamino's USDC excess spread over the 3-month T-Bill steepens by +1.08 percentage points per utilization point above the 45% kink ($t = +2.25$, $p = 0.024$) and compresses by -6.57 basis points for every 1 percentage point of borrowing share captured by Jupiter Lend ($t = -3.69$, $p = 0.00023$). Fourth, market crashes induce asymmetric balance-sheet contraction alongside an on-chain stablecoin safe-haven bid: when SOL drops, next-snapshot debt contracts more steeply (+0.6121, $t = +10.86$) than it expands on rallies (+0.4708, $t = +5.10$), utilization spikes mechanically as collateral shrinks, and yet aggregate Solana stablecoin circulation grows (+0.16% mean / +0.17% median across 89 crash days since 2024).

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

| Regressor | $\Delta \ln(\mathrm{Total Borrowed})_t$ | $\Delta \ln(\mathrm{Gross Deposits})_t$ | $\Delta \mathrm{Util}_t$ (pp) | $\Delta \ln(\mathrm{Kamino Borrowed})_t$ |
| :--- | :---: | :---: | :---: | :---: |
| Constant | -0.0634 (-0.15) | +0.1914 (+1.39) | +0.0257 (+0.62) | +0.4494 (+0.78) |
| $\mathrm{SOL Return}_t$ (%) | +0.0022 (+0.06) | +0.0118 (+0.81) | +0.0019 (+0.41) | +0.0448 (+0.81) |
| **$\mathrm{SOL Return}_{t-1}$ (%)** | **+0.5484*** (+11.31) | **+0.7121*** (+27.49) | **-0.0440*** (-6.83) | **+0.5761*** (+9.30) |
| $\Delta \ln(\mathrm{Stablecoins})_t$ (%) | -0.2900 (-0.94) | -0.0747 (-0.94) | -0.0272 (-0.81) | -0.1045 (-0.23) |
| **$\Delta \ln(\mathrm{Stablecoins})_{t-1}$ (%)** | +0.1761 (+0.73) | **+0.1068*** (+2.07) | +0.0036 (+0.12) | +0.1815 (+0.52) |
| $\mathrm{SOL Intraday Range}_t$ (%) | +0.0665 (+0.98) | +0.0077 (+0.33) | +0.0121 (+1.48) | +0.1292 (+1.10) |
| $\Delta \mathrm{3M T-Bill}_t$ (bps) | -0.0665 (-1.23) | -0.0242 (-0.89) | -0.0078 (-0.95) | -0.1194 (-1.53) |
| **Observations ($N$)** | **1,165** | **1,165** | **1,165** | **1,163** |
| **$R^2$** | **0.0485** | **0.5973** | **0.0216** | **0.0297** |

*Note:* Newey-West HAC (14-day lag) $t$-statistics in parentheses. Source: `data/tables/table2_credit_transmission.csv`.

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

*Note:* Newey-West HAC (14-day lag) $t$-statistics in parentheses. Source: `data/tables/table3_kink_rate_passthrough.csv`.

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

| Slope Regressor | $\Delta \ln(\mathrm{Total Borrowed})_t$ | $\Delta \ln(\mathrm{Gross Deposits})_t$ | $\Delta \mathrm{Util}_t$ (pp) |
| :--- | :---: | :---: | :---: |
| **$\mathrm{SOL Downside}_{t-1}$ ($\min(\mathrm{Ret}_{t-1}, 0)$)** | **+0.6121** (+10.86) | **+0.6492** (+22.89) | **-0.0242** (-2.93) |
| **$\mathrm{SOL Upside}_{t-1}$ ($\max(\mathrm{Ret}_{t-1}, 0)$)** | **+0.4708** (+5.10) | **+0.7605** (+18.39) | **-0.0634** (-5.27) |
| $\Delta \ln(\mathrm{Stablecoins})_{t-1}$ (%) | +0.1238 (+0.69) | **+0.0908** (+2.35) | -0.0007 (-0.03) |
| $\mathrm{SOL Intraday Range}_t$ (%) | +0.0722 (+1.08) | -0.0108 (-0.52) | +0.0101 (+1.21) |
| **$R^2$** | **0.0466** | **0.5974** | **0.0221** |

*Note:* Panel A computes winsorized daily changes across post-launch regimes (`table4_crash_cells.csv`). Panel B estimates piecewise Newey-West HAC (14-day lag) slopes matching UTC 00:00 DeFiLlama snapshot alignment (`table4_crash_asymmetry.csv`).

Panel B reveals a clean economic asymmetry predicted by Hypothesis H4:

* **Downside Borrowing Contraction Is Steeper Than Upside Leverage:** A -10% prior-day SOL drop drives a -6.12% contraction in borrowed debt ($+0.6121 \times (-10\%)$, $t = +10.86$), nearly 30% steeper in magnitude than the +4.71% debt expansion triggered by a +10% rally ($+0.4708 \times 10\%$, $t = +5.10$). Algorithmic liquidations and automated de-risking execute rapidly on collateral declines, whereas discretionary loop leverage builds more gradually.
* **Utilization Spikes on Crashes, Drops on Rallies:** For gross deposits, rallies expand dollar collateral at +0.7605 per +1% SOL return versus +0.6492 on crashes (partly cushioned by stablecoin inflows). Consequently, on crashes, utilization *rises* by +0.24 pp per -10% drop ($-0.0242 \times (-10\%)$, $t = -2.93$) because collateral shrinks faster than borrowers deleverage, whereas on rallies utilization *drops* by -0.63 pp per +10% gain ($-0.0634 \times 10\%$, $t = -5.27$).
* **On-Chain Stablecoin Safe-Haven Bid:** Across the 89 severe crash days since 2024 (SOL $\le -5$%, mean -7.86%), median on-chain credit contracts by -0.38% yet Solana stablecoin circulation *expands* by +0.16% mean (+0.17% median)—far stronger than normal-day median stablecoin growth (+0.01%). Capital exiting volatile collateral on crash days rotates into tokenized cash instruments inside the Solana ecosystem rather than exiting on-chain rails (Figure 4).

![Asymmetric Deleveraging and Safe-Haven Stablecoin Flows](../figures/fig4_crash_deleveraging_safety.png)
*Figure 4.* Panel A plots binned mean responses and asymmetric piecewise slopes of next-snapshot borrowing and gross deposits against prior-day SOL returns. Panel B compares winsorized daily changes across Crash ($\le -5\%$), Normal, and Rally ($\ge +5\%$) days, showing debt contraction alongside positive crash-day stablecoin inflows.

---

## 5. Discussion, Policy Implications, and Limitations

### 5.1 Implications for Decentralized Financial Stability

Two macro-financial conclusions emerge from Solana's 2023–2026 credit history. First, **multi-issuer stablecoin diversification reduces single-issuer tail risk without fragmenting lending efficiency**: despite `USDC + USDT` losing more than 31 percentage points of supply share since 2023 Q4, ecosystem stablecoin liquidity kept expanding through crash days (+0.16% mean daily growth) and fed directly into lending vault capacity ($\beta = +0.1068$ lag-1 deposit transmission). Second, **aggregator distribution dominates protocol stickiness**: Jupiter Lend's rise from zero to 44.19% debt share in 2026 Q2–Q4 (while compressing Kamino's excess dollar spreads by -6.57 bps per share point) shows that routing and front-end aggregation convert smart-contract lending pools into near-commodity liquidity backends competing tightly around risk-free T-Bill yields.

### 5.2 Methodological Scope and Limitations

Several boundaries merit transparency. First, DeFiLlama daily protocol aggregates cannot directly isolate wallet-level liquidation fees from voluntary borrower repayments within daily borrowed-debt changes; wallet-slot transaction traces (matching Kamino Reserve obligation PDAs) remain an exciting extension. Second, our `^IRX` 3-month Treasury series captures benchmark TradFi risk-free yields without incorporating temporary liquidity-mining token incentives issued by entering protocols, which partly explain localized spread compression around Jupiter Lend's 2025–2026 launch. Third, Jupiter Lend's APY vault series covers 281 days versus 1,130–1,134 days for Kamino and Save, making its full-cycle macro rate pass-through coefficient less precisely estimated ($t = +0.84$) than Kamino's ($t = +4.66$).

---

## 6. Conclusion

Across 1,167 daily observations spanning October 2023 to December 2026, Solana's decentralized banking sector matured from a concentrated Kamino/USDC-dominated periphery yielding over 11% APY into a contested, multi-protocol credit system backed by \$12.85 billion across twelve stablecoins whose marginal dollar pricing benchmarks tightly to U.S. Treasury bills. Restoring gross deposits shows a strongly pro-cyclical, snapshot-aligned collateral multiplier (+0.55 borrowing elasticity, +0.71 deposit elasticity), nonlinear +1.08 percentage-point kink pricing above 45% utilization, -6.57 bps competitive spread compression per point of rival borrowing share, and resilient on-chain stablecoin safe-haven inflows during equity-like crypto crashes. Decentralized credit on high-throughput blockchains thus replicates classical shadow-banking pro-cyclicality while achieving levels of rate pass-through and issuer contestability rarely seen in legacy banking systems.

---

## References

1. Brunnermeier, M. K., & Pedersen, L. H. (2009). Market liquidity and funding liquidity. *Review of Financial Studies*, 22(6), 2201–2238.
2. Gorton, G., & Metrick, A. (2012). Securitized banking and the run on repo. *Journal of Financial Economics*, 104(3), 425–451.
3. Lehar, A., & Parlour, C. A. (2022). Systemic fragility in decentralized markets. *SSRN Working Paper*.
4. Makarov, I., & Schoar, A. (2022). Cryptocurrencies and decentralized finance (DeFi). *Brookings Papers on Economic Activity*, 2022(1), 141–215.
5. Rivera, F., Saleh, F., & Vohra, R. (2023). Equilibrium interest rates in DeFi lending protocols. *Working Paper*.
6. Tinn, K. (2024). Stablecoins, collateralized credit, and monetary transmission on public blockchains. *Journal of Financial Intermediation* (forthcoming / working paper).
