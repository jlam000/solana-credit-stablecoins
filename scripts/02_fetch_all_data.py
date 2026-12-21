"""
Step 2 (Paper #7): Fetch full historical Solana Credit, Stablecoin Circulation,
Money-Market Yield Charts, Macro Risk-Free Rates (^IRX), and Crypto Volatility.

Saves structured files under data/.
"""
from __future__ import annotations

import json
from pathlib import Path
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SESS = requests.Session()
SESS.headers.update({"User-Agent": "SolanaCreditStablecoinResearch/1.0", "Accept": "application/json"})


def get_json(url: str, timeout: int = 30):
    r = SESS.get(url, timeout=timeout)
    r.raise_for_status()
    return r.json()


def parse_chain_tvl(proto_json: dict, chain_key: str, col_name: str) -> pd.DataFrame:
    arr = proto_json.get("chainTvls", {}).get(chain_key, {}).get("tvl", [])
    rows = []
    for item in arr:
        dt = pd.to_datetime(int(item["date"]), unit="s", utc=True).strftime("%Y-%m-%d")
        rows.append((dt, float(item.get("totalLiquidityUSD") or 0.0)))
    df = pd.DataFrame(rows, columns=["date", col_name]).drop_duplicates("date", keep="last")
    return df


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("1. Fetching Solana Lending Protocols (Kamino, Save/Solend, Jupiter Lend, Marginfi)...")
    lending_frames = []
    for slug, prefix in [
        ("kamino-lend", "kamino"),
        ("solend", "solend"),
        ("jupiter-lend", "jup"),
        ("marginfi-lending", "marginfi"),
    ]:
        try:
            pj = get_json(f"https://api.llama.fi/protocol/{slug}", timeout=45)
            tvl_df = parse_chain_tvl(pj, "Solana", f"{prefix}_tvl")
            bor_df = parse_chain_tvl(pj, "Solana-borrowed", f"{prefix}_borrowed")
            m = tvl_df.merge(bor_df, on="date", how="outer")
            lending_frames.append(m)
            print(f"  {slug:16s}: tvl={len(tvl_df)}, borrowed={len(bor_df)}")
        except Exception as e:
            print(f"  {slug:16s}: WARN {e}")

    lend_all = lending_frames[0]
    for f in lending_frames[1:]:
        lend_all = lend_all.merge(f, on="date", how="outer")
    lend_all = lend_all.sort_values("date").reset_index(drop=True)
    lend_all.to_csv(DATA_DIR / "solana_lending_tvl_borrow.csv", index=False)

    print("2. Fetching Solana Stablecoin Supply Histories...")
    sc_tot = get_json("https://stablecoins.llama.fi/stablecoincharts/Solana")
    sc_rows = []
    for item in sc_tot:
        dt = pd.to_datetime(int(item["date"]), unit="s", utc=True).strftime("%Y-%m-%d")
        circ = item.get("totalCirculatingUSD") or {}
        sc_rows.append({
            "date": dt,
            "sc_total_usd": sum(float(v or 0) for v in circ.values()),
            "sc_pegged_usd": float(circ.get("peggedUSD") or 0.0),
            "sc_pegged_eur": float(circ.get("peggedEUR") or 0.0),
        })
    sc_df = pd.DataFrame(sc_rows).drop_duplicates("date", keep="last").sort_values("date")

    # Individual top Solana stablecoins dynamically discovered
    scs = get_json("https://stablecoins.llama.fi/stablecoins?includePrices=true").get("peggedAssets", [])
    sol_scs = [s for s in scs if "Solana" in s.get("chainCirculating", {})]
    sol_scs.sort(key=lambda s: s["chainCirculating"]["Solana"].get("current", {}).get("peggedUSD", 0) or 0, reverse=True)
    top_sc_meta = []
    for s in sol_scs[:12]:
        sid = s["id"]
        sym = s["symbol"]
        cur = float(s["chainCirculating"]["Solana"].get("current", {}).get("peggedUSD", 0) or 0)
        top_sc_meta.append({"id": sid, "symbol": sym, "name": s.get("name"), "cur_solana_usd": cur})
        try:
            hist = get_json(f"https://stablecoins.llama.fi/stablecoincharts/Solana?stablecoin={sid}")
            h_df = pd.DataFrame([
                (
                    pd.to_datetime(int(x["date"]), unit="s", utc=True).strftime("%Y-%m-%d"),
                    float((x.get("totalCirculatingUSD") or {}).get("peggedUSD") or 0.0),
                )
                for x in hist
            ], columns=["date", f"sc_{sym}"]).drop_duplicates("date", keep="last")
            sc_df = sc_df.merge(h_df, on="date", how="left")
            print(f"  Stablecoin {sym:8s} (id={sid}): {len(h_df)} days, current=${cur/1e6:.1f}M")
        except Exception as e:
            print(f"  Stablecoin {sym}: WARN {e}")

    (DATA_DIR / "stablecoin_meta.json").write_text(json.dumps(top_sc_meta, indent=2), encoding="utf-8")
    sc_df.to_csv(DATA_DIR / "solana_stablecoins_daily.csv", index=False)

    print("3. Fetching Solana Money-Market Yield Histories (yields.llama.fi)...")
    yp = get_json("https://yields.llama.fi/pools").get("data", [])
    sol_pools = [
        p for p in yp
        if p.get("chain") == "Solana"
        and p.get("project") in {"kamino-lend", "jupiter-lend", "save", "solend", "marginfi"}
        and (p.get("tvlUsd") or 0) >= 500_000
    ]
    sol_pools.sort(key=lambda x: x.get("tvlUsd") or 0, reverse=True)
    CORE_POOL_IDS = {
        "d2141a59-c199-4be7-8d4b-c8223954836b",  # kamino-lend USDC SOL/BTC (1130d)
        "525b2dab-ea6a-4cbc-a07f-84ce561d1f83",  # kamino-lend SOL SOL/BTC (1130d)
        "dde4c16c-504d-470b-9404-006287ce0906",  # save USDC Main (1666d)
        "1170b465-309b-4026-b10d-abdf7b1ac369",  # save SOL Main (1668d)
        "d783c8df-e2ed-44b4-8317-161ccc1b5f06",  # jupiter-lend USDC Earn (281d)
    }
    selected = list(sol_pools[:35])
    seen_ids = {p["pool"] for p in selected}
    for p in sol_pools:
        if p["pool"] in CORE_POOL_IDS and p["pool"] not in seen_ids:
            selected.append(p)
            seen_ids.add(p["pool"])

    yield_rows = []
    pool_meta = []
    for p in selected:
        pid = p["pool"]
        try:
            ch = get_json(f"https://yields.llama.fi/chart/{pid}").get("data", [])
            if len(ch) < 30:
                continue
            pool_meta.append({
                "pool": pid, "project": p["project"], "symbol": p["symbol"],
                "poolMeta": p.get("poolMeta"), "tvlUsd": p.get("tvlUsd"), "n_days": len(ch),
            })
            for pt in ch:
                yield_rows.append({
                    "date": str(pt["timestamp"])[:10],
                    "pool": pid,
                    "project": p["project"],
                    "symbol": p["symbol"],
                    "tvl_usd": pt.get("tvlUsd"),
                    "apy": pt.get("apy"),
                    "apy_base": pt.get("apyBase"),
                    "apy_reward": pt.get("apyReward"),
                })
        except Exception:
            pass
    pd.DataFrame(yield_rows).to_csv(DATA_DIR / "solana_yield_charts.csv.gz", index=False, compression="gzip")
    (DATA_DIR / "yield_pool_meta.json").write_text(json.dumps(pool_meta, indent=2), encoding="utf-8")
    print(f"  Saved {len(pool_meta)} pool yield charts ({len(yield_rows):,} rows)")

    print("4. Fetching Macro Rates (Yahoo ^IRX 3M T-Bill) & Binance SOLUSDT / BTCUSDT daily klines...")
    # Yahoo ^IRX 5y daily
    irx = get_json("https://query1.finance.yahoo.com/v8/finance/chart/%5EIRX?range=5y&interval=1d")
    res = irx["chart"]["result"][0]
    irx_df = pd.DataFrame({
        "date": pd.to_datetime(res["timestamp"], unit="s", utc=True).strftime("%Y-%m-%d"),
        "tbill_3m_pct": res["indicators"]["quote"][0]["close"],
    }).drop_duplicates("date", keep="last")

    # Paginated Binance SOL & BTC 2022-01-01 .. 2026-12-21
    def fetch_binance_1d(sym: str) -> pd.DataFrame:
        rows = []
        start_ms = int(pd.Timestamp("2022-01-01T00:00:00Z").timestamp() * 1000)
        while True:
            arr = get_json(f"https://api.binance.com/api/v3/klines?symbol={sym}&interval=1d&startTime={start_ms}&limit=1000")
            if not arr:
                break
            rows.extend(arr)
            if len(arr) < 1000:
                break
            start_ms = int(arr[-1][0]) + 86400000
        prefix = sym.replace("USDT", "").lower()
        return pd.DataFrame([
            {
                "date": pd.to_datetime(int(r[0]), unit="ms", utc=True).strftime("%Y-%m-%d"),
                f"{prefix}_close": float(r[4]),
                f"{prefix}_range_pct": (float(r[2]) - float(r[3])) / float(r[4]) * 100.0,
                f"{prefix}_vol_usd": float(r[7]),
            }
            for r in rows
        ]).drop_duplicates("date", keep="last")

    sol_df = fetch_binance_1d("SOLUSDT")
    btc_df = fetch_binance_1d("BTCUSDT")
    macro = sol_df.merge(btc_df, on="date", how="outer").merge(irx_df, on="date", how="outer").sort_values("date")
    macro.to_csv(DATA_DIR / "macro_crypto_rates.csv", index=False)
    print(f"  Saved macro_crypto_rates.csv: {len(macro)} days ({macro['date'].min()}..{macro['date'].max()})")


if __name__ == "__main__":
    main()
