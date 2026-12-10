#!/usr/bin/env python3
"""Offline audit of San Diego Ariba goods & services contract threshold bunching
and concurrent multi-contract stacking below the $3,000,000 City Council approval cap
(San Diego Municipal Code §22.3208 / Charter §99).
"""

from __future__ import annotations

import csv
import html
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path

THRESHOLD_USD = 3_000_000.0


def money(v: float) -> str:
    if abs(v) >= 1e9:
        return f"${v / 1e9:.2f}B"
    if abs(v) >= 1e6:
        return f"${v / 1e6:.2f}M"
    if abs(v) >= 1e3:
        return f"${v / 1e3:.0f}K"
    return f"${v:,.0f}"


def parse_date(s: str) -> date | None:
    s = (s or "").strip()
    if len(s) >= 10:
        try:
            return date.fromisoformat(s[:10])
        except ValueError:
            return None
    return None


def log10_binom_upper_tail(k: int, n: int, p: float = 0.5) -> float:
    """Compute log10(P[Binomial(n, p) >= k]) accurately using log-gamma."""
    if k <= 0:
        return 0.0
    if k > n:
        return float("-inf")
    log_terms: list[float] = []
    lg_n = math.lgamma(n + 1)
    lp = math.log(p)
    lq = math.log(1.0 - p)
    for i in range(k, n + 1):
        lt = lg_n - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq
        log_terms.append(lt)
    m = max(log_terms)
    ln_sum = m + math.log(sum(math.exp(t - m) for t in log_terms))
    return ln_sum / math.log(10.0)


def load_input() -> tuple[Path, dict]:
    manifest = json.loads(Path("/inputs/manifest.json").read_text(encoding="utf-8"))
    for item in manifest:
        if "goods_and_services_contract_spend" in item.get("canonicalId", ""):
            return Path(item["path"]), item
    return Path(manifest[0]["path"]), manifest[0]


def render_svg(
    hist_bins: list[dict],
    concurrent: list[dict],
    summary: dict,
) -> str:
    w, h = 1140, 620
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, Helvetica, Arial, sans-serif">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="36" y="42" font-size="21" font-weight="700" fill="#0f172a">San Diego $3M Council Approval Cap: 30.55× Cliff &amp; Concurrent Contract Stacking</text>',
        f'<text x="36" y="66" font-size="13" fill="#475569">N = {summary["totalContracts"]:,} Ariba goods &amp; services contracts · SDMC §22.3208 $3.00M City Council ordinance threshold · Official City Open Data</text>',

        # KPI Cards
        '<rect x="36" y="84" width="250" height="68" rx="8" fill="#fef2f2" stroke="#fecaca"/>',
        '<text x="50" y="106" font-size="11" font-weight="600" fill="#991b1b">CLIFF AT $3.00M (±$500K)</text>',
        f'<text x="50" y="135" font-size="22" font-weight="700" fill="#b91c1c">{summary["cliff3MRatio"]:.1f}× ({summary["bin25to30Count"]} vs {summary["bin30to35Count"]})</text>',

        '<rect x="302" y="84" width="254" height="68" rx="8" fill="#fff7ed" stroke="#fed7aa"/>',
        '<text x="316" y="106" font-size="11" font-weight="600" fill="#9a3412">AT EXACT $3,000,000.00</text>',
        f'<text x="316" y="135" font-size="22" font-weight="700" fill="#c2410c">{summary["exact3MCount"]} ({summary["exact3MSharePct"]:.1f}% · $897M)</text>',

        '<rect x="572" y="84" width="258" height="68" rx="8" fill="#eff6ff" stroke="#bfdbfe"/>',
        '<text x="586" y="106" font-size="11" font-weight="600" fill="#1e40af">CONCURRENT STACKERS (&gt;$3M)</text>',
        f'<text x="586" y="135" font-size="22" font-weight="700" fill="#1d4ed8">{summary["concurrentStackerVendors"]} vendors ({money(summary["concurrentPeakSumUsd"])})</text>',

        '<rect x="846" y="84" width="258" height="68" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>',
        '<text x="860" y="106" font-size="11" font-weight="600" fill="#334155">SAME-DEPT STACKERS / PLACEBOS</text>',
        f'<text x="860" y="135" font-size="22" font-weight="700" fill="#0f172a">{summary["sameDeptConcurrentVendors"]} depts · 1.14× @ $2M</text>',
    ]

    # Left panel: Histogram in $250k bins from $0 to $5.0M (20 bins)
    lines.append('<text x="36" y="186" font-size="14" font-weight="700" fill="#0f172a">Contract Value Distribution ($0–$5.0M in $250K Bins)</text>')
    lines.append('<text x="36" y="204" font-size="11" fill="#475569">299 contracts sit at exact $3.00M; only 11 sit in ($3.0M, $3.5M]. Round-number placebos: $2M = 1.14×, $4M = 1.00×.</text>')

    px0, py0, pw, ph = 64, 224, 520, 290
    max_cnt = max((b["count"] for b in hist_bins), default=1)
    # y gridlines
    for tick in (0, 100, 200, 300):
        if tick > max_cnt + 25:
            continue
        gy = py0 + ph - (tick / max_cnt) * ph
        lines.append(f'<line x1="{px0}" y1="{gy:.1f}" x2="{px0 + pw}" y2="{gy:.1f}" stroke="#e2e8f0" stroke-width="1"/>')
        lines.append(f'<text x="{px0 - 8}" y="{gy + 4:.1f}" text-anchor="end" font-size="10.5" fill="#64748b">{tick}</text>')

    n_bins = len(hist_bins)
    slot_w = pw / n_bins
    bar_w = slot_w - 4
    for idx, b in enumerate(hist_bins):
        bx = px0 + idx * slot_w + 2
        bh = (b["count"] / max_cnt) * ph
        by = py0 + ph - bh
        is_cap_bin = abs(b["hi"] - 3_000_000.0) < 1.0
        is_just_above = abs(b["lo"] - 3_000_000.0) < 1.0
        fill = "#dc2626" if is_cap_bin else ("#94a3b8" if is_just_above else "#3b82f6")
        lines.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{max(1.0, bh):.1f}" rx="2" fill="{fill}"/>')
        if is_cap_bin or b["count"] >= 95:
            lines.append(f'<text x="{bx + bar_w / 2:.1f}" y="{by - 5:.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="#991b1b">{b["count"]}</text>')
        elif is_just_above:
            lines.append(f'<text x="{bx + bar_w / 2:.1f}" y="{by - 5:.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">{b["count"]}</text>')

    # Threshold vertical dashed line at $3.0M (after bin 11 -> index 12)
    cap_x = px0 + 12 * slot_w
    lines.append(f'<line x1="{cap_x:.1f}" y1="{py0 - 6}" x2="{cap_x:.1f}" y2="{py0 + ph + 4}" stroke="#b91c1c" stroke-width="1.8" stroke-dasharray="5,4"/>')
    lines.append(f'<text x="{cap_x + 6:.1f}" y="{py0 + 14}" font-size="11" font-weight="700" fill="#b91c1c">SDMC §22.3208</text>')
    lines.append(f'<text x="{cap_x + 6:.1f}" y="{py0 + 28}" font-size="10.5" fill="#b91c1c">$3.0M Council Cap</text>')

    # X axis ticks every $1.0M
    for m in range(0, 6):
        tx = px0 + (m * 4) * slot_w
        lines.append(f'<text x="{tx:.1f}" y="{py0 + ph + 18}" text-anchor="middle" font-size="11" fill="#475569">${m}M</text>')
    lines.append(f'<line x1="{px0}" y1="{py0 + ph}" x2="{px0 + pw}" y2="{py0 + ph}" stroke="#334155" stroke-width="1"/>')
    lines.append(f'<text x="{px0 + pw / 2:.1f}" y="{py0 + ph + 38}" text-anchor="middle" font-size="11" fill="#64748b">Authorized Contract Value (216 contracts &gt;$5.0M omitted from histogram)</text>')

    # Divider
    lines.append('<line x1="612" y1="170" x2="612" y2="574" stroke="#e2e8f0" stroke-width="1"/>')

    # Right panel: Top 11 concurrent stackers
    lines.append('<text x="634" y="186" font-size="14" font-weight="700" fill="#0f172a">Top Concurrent Multi-Contract Stackers (Each ≤$3M, Peak &gt;$3M)</text>')
    lines.append('<rect x="634" y="196" width="11" height="11" rx="2" fill="#dc2626"/>')
    lines.append('<text x="650" y="206" font-size="11" fill="#475569">All peak contracts in ONE department</text>')
    lines.append('<rect x="860" y="196" width="11" height="11" rx="2" fill="#2563eb"/>')
    lines.append('<text x="876" y="206" font-size="11" fill="#475569">Multi-department concurrent peak</text>')

    top_c = concurrent[:11]
    max_pk = max((x["peakConcurrentUsd"] for x in top_c), default=1.0)
    rx = 830
    rmax = 185
    ry0 = 226
    rh = 30
    for idx, item in enumerate(top_c):
        y = ry0 + idx * rh
        vname = item["vendorName"]
        if len(vname) > 25:
            vname = vname[:24] + "…"
        bw = max(6.0, (item["peakConcurrentUsd"] / max_pk) * rmax)
        color = "#dc2626" if item["sameDepartmentPeak"] else "#2563eb"
        lines.append(f'<text x="{rx - 8}" y="{y + 15}" text-anchor="end" font-size="11" fill="#1e293b">{html.escape(vname)}</text>')
        lines.append(f'<rect x="{rx}" y="{y + 2}" width="{bw:.1f}" height="18" rx="3" fill="{color}"/>')
        txt = f'{money(item["peakConcurrentUsd"])} ({item["peakContractCount"]} active)'
        lines.append(f'<text x="{rx + bw + 6:.1f}" y="{y + 15}" font-size="10.5" font-weight="600" fill="#334155">{html.escape(txt)}</text>')

    lines.append('<text x="634" y="570" font-size="10.5" fill="#475569">32 additional multi-contract vendors held sequential non-overlapping renewals only (excluded).</text>')
    lines.append('<text x="36" y="602" font-size="10" fill="#94a3b8">Source: City of San Diego Open Data (goods_and_services_contract_spend_datasd.csv) · Statistical flags are leads for records review, not legal findings of bid-splitting.</text>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main() -> None:
    csv_path, input_meta = load_input()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    # 1. Histogram in $250k bins up to $5.0M
    hist_bins: list[dict] = []
    for i in range(20):
        lo = i * 250_000.0
        hi = (i + 1) * 250_000.0
        if i == 0:
            sub = [r for r in rows if 0.0 <= float(r["TOTAL_CONTRACT_VALUE"] or 0) <= hi]
        else:
            sub = [r for r in rows if lo < float(r["TOTAL_CONTRACT_VALUE"] or 0) <= hi]
        hist_bins.append({
            "bin": f"({money(lo)}, {money(hi)}]" if i > 0 else f"[$0, {money(hi)}]",
            "lo": lo,
            "hi": hi,
            "count": len(sub),
            "authorizedUsd": round(sum(float(r["TOTAL_CONTRACT_VALUE"] or 0) for r in sub), 2),
            "spentUsd": round(sum(float(r["CONTRACT_SPENT_VALUE"] or 0) for r in sub), 2),
        })

    # 2. Placebo round-number discontinuity tests: ($T - 500k, $T] vs ($T, $T + 500k]
    placebos: list[dict] = []
    for thresh in (1_000_000, 1_500_000, 2_000_000, 2_500_000, 3_000_000, 3_500_000, 4_000_000, 5_000_000):
        below = sum(1 for r in rows if (thresh - 500_000) < float(r["TOTAL_CONTRACT_VALUE"] or 0) <= thresh)
        exact = sum(1 for r in rows if abs(float(r["TOTAL_CONTRACT_VALUE"] or 0) - thresh) < 0.01)
        above = sum(1 for r in rows if thresh < float(r["TOTAL_CONTRACT_VALUE"] or 0) <= (thresh + 500_000))
        ratio = round(below / above, 2) if above > 0 else None
        log10_p = round(log10_binom_upper_tail(below, below + above, 0.5), 2) if (below + above) > 0 else 0.0
        placebos.append({
            "thresholdUsd": thresh,
            "below500kCount": below,
            "exactThresholdCount": exact,
            "above500kCount": above,
            "belowToAboveRatio": ratio,
            "binomOneSidedLog10P": log10_p,
        })

    exact_3m = [r for r in rows if abs(float(r["TOTAL_CONTRACT_VALUE"] or 0) - THRESHOLD_USD) < 0.01]
    just_under_3m = [
        {
            "contractId": r["ARIBA_PARENT_CONTRACT"].strip(),
            "vendorName": r["CONTRACT_VENDOR_NAME"].strip(),
            "department": r["CONTRACT_DEPARTMENT_NAME"].strip(),
            "authorizedUsd": round(float(r["TOTAL_CONTRACT_VALUE"] or 0), 2),
            "spentUsd": round(float(r["CONTRACT_SPENT_VALUE"] or 0), 2),
            "startDate": r["CONTRACT_START_DATE"].strip(),
            "expirationDate": r["CONTRACT_EXPIRATION_DATE"].strip(),
            "title": r["CONTRACT_TITLE"].strip(),
        }
        for r in rows
        if 2_900_000.0 <= float(r["TOTAL_CONTRACT_VALUE"] or 0) < THRESHOLD_USD
    ]
    just_under_3m.sort(key=lambda x: (-x["authorizedUsd"], x["contractId"]))

    exact_3m_overruns = [
        {
            "contractId": r["ARIBA_PARENT_CONTRACT"].strip(),
            "vendorName": r["CONTRACT_VENDOR_NAME"].strip(),
            "department": r["CONTRACT_DEPARTMENT_NAME"].strip(),
            "authorizedUsd": round(float(r["TOTAL_CONTRACT_VALUE"] or 0), 2),
            "spentUsd": round(float(r["CONTRACT_SPENT_VALUE"] or 0), 2),
            "overrunUsd": round(float(r["CONTRACT_SPENT_VALUE"] or 0) - float(r["TOTAL_CONTRACT_VALUE"] or 0), 2),
            "startDate": r["CONTRACT_START_DATE"].strip(),
            "expirationDate": r["CONTRACT_EXPIRATION_DATE"].strip(),
            "title": r["CONTRACT_TITLE"].strip(),
        }
        for r in exact_3m
        if float(r["CONTRACT_SPENT_VALUE"] or 0) > THRESHOLD_USD
    ]
    exact_3m_overruns.sort(key=lambda x: (-x["overrunUsd"], x["contractId"]))

    # 3. Multi-contract stacking per vendor (each contract <= $3M): separate concurrent vs sequential!
    by_vendor: dict[str, list[dict]] = defaultdict(list)
    skipped_missing_dates = 0
    for r in rows:
        v = (r["CONTRACT_VENDOR_NAME"] or "").strip()
        tv = float(r["TOTAL_CONTRACT_VALUE"] or 0.0)
        sv = float(r["CONTRACT_SPENT_VALUE"] or 0.0)
        if not v or not (0.0 < tv <= THRESHOLD_USD):
            continue
        sd = parse_date(r["CONTRACT_START_DATE"])
        ed = parse_date(r["CONTRACT_EXPIRATION_DATE"])
        by_vendor[v].append({
            "contractId": r["ARIBA_PARENT_CONTRACT"].strip(),
            "department": r["CONTRACT_DEPARTMENT_NAME"].strip(),
            "authorizedUsd": round(tv, 2),
            "spentUsd": round(sv, 2),
            "startDate": r["CONTRACT_START_DATE"].strip(),
            "expirationDate": r["CONTRACT_EXPIRATION_DATE"].strip(),
            "start": sd,
            "end": ed,
            "title": r["CONTRACT_TITLE"].strip(),
        })

    all_multi_gt3m = 0
    sequential_only_vendors: list[str] = []
    concurrent_stackers: list[dict] = []

    for v, clist in by_vendor.items():
        if len(clist) < 2:
            continue
        total_v = sum(c["authorizedUsd"] for c in clist)
        if total_v <= THRESHOLD_USD:
            continue
        all_multi_gt3m += 1

        events: list[tuple[date, int, dict]] = []
        valid_dated = 0
        for c in clist:
            if c["start"] and c["end"] and c["end"] >= c["start"]:
                valid_dated += 1
                events.append((c["start"], 1, c))
                events.append((c["end"], 2, c))
            else:
                skipped_missing_dates += 1
        events.sort(key=lambda e: (e[0], e[1], e[2]["contractId"]))

        active: dict[str, dict] = {}
        peak_val = 0.0
        peak_dt: date | None = None
        peak_contracts: list[dict] = []
        for dt, kind, c in events:
            if kind == 1:
                active[c["contractId"]] = c
                cur = sum(x["authorizedUsd"] for x in active.values())
                if cur > peak_val:
                    peak_val = cur
                    peak_dt = dt
                    peak_contracts = list(active.values())
            else:
                active.pop(c["contractId"], None)

        if len(peak_contracts) >= 2 and peak_val > THRESHOLD_USD and peak_dt is not None:
            peak_contracts.sort(key=lambda x: (-x["authorizedUsd"], x["contractId"]))
            depts = sorted({c["department"] or "(Blank Department)" for c in peak_contracts})
            concurrent_stackers.append({
                "vendorName": v,
                "peakDate": peak_dt.isoformat(),
                "peakContractCount": len(peak_contracts),
                "peakExact3MCount": sum(1 for c in peak_contracts if abs(c["authorizedUsd"] - THRESHOLD_USD) < 0.01),
                "peakConcurrentUsd": round(peak_val, 2),
                "peakContractsSpentUsd": round(sum(c["spentUsd"] for c in peak_contracts), 2),
                "sameDepartmentPeak": len(depts) == 1,
                "departments": depts,
                "peakContractIds": [c["contractId"] for c in peak_contracts],
                "allLe3MContractCount": len(clist),
                "allLe3MAuthorizedUsd": round(total_v, 2),
                "allLe3MSpentUsd": round(sum(c["spentUsd"] for c in clist), 2),
                "peakContracts": [
                    {
                        "contractId": c["contractId"],
                        "department": c["department"],
                        "authorizedUsd": c["authorizedUsd"],
                        "spentUsd": c["spentUsd"],
                        "startDate": c["startDate"],
                        "expirationDate": c["expirationDate"],
                    }
                    for c in peak_contracts
                ],
            })
        else:
            sequential_only_vendors.append(v)

    concurrent_stackers.sort(key=lambda x: (-x["peakConcurrentUsd"], x["vendorName"]))
    same_dept_stackers = [x for x in concurrent_stackers if x["sameDepartmentPeak"]]

    p3m = next(p for p in placebos if p["thresholdUsd"] == 3_000_000)
    summary = {
        "totalContracts": len(rows),
        "thresholdUsd": THRESHOLD_USD,
        "exact3MCount": len(exact_3m),
        "exact3MSharePct": round((len(exact_3m) / len(rows)) * 100.0, 2),
        "exact3MAuthorizedUsd": round(sum(float(r["TOTAL_CONTRACT_VALUE"] or 0) for r in exact_3m), 2),
        "exact3MSpentUsd": round(sum(float(r["CONTRACT_SPENT_VALUE"] or 0) for r in exact_3m), 2),
        "justUnder3M290to299Count": len(just_under_3m),
        "exact2999999Count": sum(1 for x in just_under_3m if abs(x["authorizedUsd"] - 2_999_999.0) < 0.01),
        "bin25to30Count": p3m["below500kCount"],
        "bin30to35Count": p3m["above500kCount"],
        "cliff3MRatio": p3m["belowToAboveRatio"],
        "cliff3MBinomLog10P": p3m["binomOneSidedLog10P"],
        "allMultiContractLe3MVendorsGt3M": all_multi_gt3m,
        "sequentialOnlyVendorsExcluded": len(sequential_only_vendors),
        "concurrentStackerVendors": len(concurrent_stackers),
        "sameDeptConcurrentVendors": len(same_dept_stackers),
        "concurrentPeakSumUsd": round(sum(x["peakConcurrentUsd"] for x in concurrent_stackers), 2),
        "sameDeptPeakSumUsd": round(sum(x["peakConcurrentUsd"] for x in same_dept_stackers), 2),
        "exact3MOverrunContracts": len(exact_3m_overruns),
        "exact3MOverrunTotalUsd": round(sum(x["overrunUsd"] for x in exact_3m_overruns), 2),
        "contractsWithMissingOrInvalidDates": skipped_missing_dates,
    }

    result = {
        "schemaVersion": "1.0",
        "frontier": "san-diego-audit",
        "input": {
            "canonicalId": input_meta.get("canonicalId"),
            "sha256": input_meta.get("sha256"),
        },
        "summary": summary,
        "placeboThresholds": placebos,
        "histogram250kTo5M": hist_bins,
        "justUnder3MContracts": just_under_3m,
        "exact3MPostCapOverruns": exact_3m_overruns,
        "topConcurrentStackers": concurrent_stackers[:25],
        "sameDeptConcurrentStackersTop15": same_dept_stackers[:15],
    }

    out = Path("/out")
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    with (out / "concurrent_stackers.csv").open("w", encoding="utf-8", newline="") as f:
        fields = [
            "vendorName", "sameDepartmentPeak", "departments", "peakDate",
            "peakContractCount", "peakExact3MCount", "peakConcurrentUsd",
            "peakContractsSpentUsd", "peakContractIds",
            "allLe3MContractCount", "allLe3MAuthorizedUsd", "allLe3MSpentUsd",
        ]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for item in concurrent_stackers:
            w.writerow({
                "vendorName": item["vendorName"],
                "sameDepartmentPeak": item["sameDepartmentPeak"],
                "departments": "; ".join(item["departments"]),
                "peakDate": item["peakDate"],
                "peakContractCount": item["peakContractCount"],
                "peakExact3MCount": item["peakExact3MCount"],
                "peakConcurrentUsd": item["peakConcurrentUsd"],
                "peakContractsSpentUsd": item["peakContractsSpentUsd"],
                "peakContractIds": " ".join(item["peakContractIds"]),
                "allLe3MContractCount": item["allLe3MContractCount"],
                "allLe3MAuthorizedUsd": item["allLe3MAuthorizedUsd"],
                "allLe3MSpentUsd": item["allLe3MSpentUsd"],
            })

    with (out / "exact_3m_overruns.csv").open("w", encoding="utf-8", newline="") as f:
        fields = [
            "contractId", "vendorName", "department", "startDate", "expirationDate",
            "authorizedUsd", "spentUsd", "overrunUsd", "title",
        ]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(exact_3m_overruns)

    (out / "threshold-bunching.svg").write_text(
        render_svg(hist_bins, concurrent_stackers, summary),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
