#!/usr/bin/env python3
"""Offline audit of San Diego Ariba goods & services contract spend:
1) Full ceiling-overrun reconciliation vs the 5 initial Westmarch Audit leads
2) Untraceable blank-vendor and blank-department contract gaps
3) Ledger integrity checks (duplicates, negative values, arithmetic consistency, zero-spend)
"""

from __future__ import annotations

import csv
import html
import json
from collections import defaultdict
from pathlib import Path

KNOWN_FIVE_LEADS = {"C265", "C303", "C87", "C1052", "C139"}


def money(v: float) -> str:
    if abs(v) >= 1e9:
        return f"${v / 1e9:.2f}B"
    if abs(v) >= 1e6:
        return f"${v / 1e6:.2f}M"
    if abs(v) >= 1e3:
        return f"${v / 1e3:.0f}K"
    return f"${v:,.0f}"


def load_input_path() -> tuple[Path, dict]:
    manifest = json.loads(Path("/inputs/manifest.json").read_text(encoding="utf-8"))
    for item in manifest:
        if "goods_and_services_contract_spend" in item.get("canonicalId", ""):
            return Path(item["path"]), item
    item = manifest[0]
    return Path(item["path"]), item


def render_svg(
    overruns: list[dict],
    blank_vendors: list[dict],
    totals: dict,
) -> str:
    w, h = 1120, 620
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, Helvetica, Arial, sans-serif">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        # Header
        '<text x="36" y="42" font-size="21" font-weight="700" fill="#0f172a">San Diego Ariba Goods &amp; Services Contracts: Overruns &amp; Blank-Payee Gaps</text>',
        f'<text x="36" y="66" font-size="13" fill="#475569">N = {totals["totalContracts"]:,} unique contracts · {money(totals["totalAuthorizedUsd"])} authorized · {money(totals["totalSpentUsd"])} spent · Official City of San Diego Open Data</text>',
        # KPI Strip
        '<rect x="36" y="84" width="248" height="68" rx="8" fill="#fef2f2" stroke="#fecaca"/>',
        '<text x="50" y="106" font-size="11" font-weight="600" fill="#991b1b">TOTAL CEILING OVERRUNS (34 CONTRACTS)</text>',
        f'<text x="50" y="135" font-size="22" font-weight="700" fill="#b91c1c">{money(totals["overrunTotalUsd"])}</text>',

        '<rect x="300" y="84" width="256" height="68" rx="8" fill="#fff7ed" stroke="#fed7aa"/>',
        '<text x="314" y="106" font-size="11" font-weight="600" fill="#9a3412">NEWLY SURFACED (29 BEYOND 5 LEADS)</text>',
        f'<text x="314" y="135" font-size="22" font-weight="700" fill="#c2410c">+{money(totals["newlySurfacedOverrunUsd"])}</text>',

        '<rect x="572" y="84" width="256" height="68" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>',
        '<text x="586" y="106" font-size="11" font-weight="600" fill="#334155">BLANK-VENDOR AUTHORIZED (14 CONTRACTS)</text>',
        f'<text x="586" y="135" font-size="22" font-weight="700" fill="#0f172a">{money(totals["blankVendorAuthorizedUsd"])}</text>',

        '<rect x="844" y="84" width="240" height="68" rx="8" fill="#eff6ff" stroke="#bfdbfe"/>',
        '<text x="858" y="106" font-size="11" font-weight="600" fill="#1e40af">BLANK-VENDOR SPENT (NO PAYEE)</text>',
        f'<text x="858" y="135" font-size="22" font-weight="700" fill="#1d4ed8">{money(totals["blankVendorSpentUsd"])}</text>',
    ]

    # Left panel: Top 12 overruns
    lines.append('<text x="36" y="184" font-size="14" font-weight="700" fill="#0f172a">Top 12 Contract Ceiling Overruns (Actual Spend Minus Authorized Ceiling)</text>')
    # Legend left
    lines.append('<rect x="36" y="194" width="11" height="11" rx="2" fill="#dc2626"/>')
    lines.append('<text x="52" y="204" font-size="11" fill="#475569">Previously listed lead (5 contracts, $38.09M)</text>')
    lines.append('<rect x="292" y="194" width="11" height="11" rx="2" fill="#f97316"/>')
    lines.append('<text x="308" y="204" font-size="11" fill="#475569">Newly surfaced overrun (29 contracts, +$13.38M)</text>')

    top12 = overruns[:12]
    max_ov = max(x["overrunUsd"] for x in top12) if top12 else 1.0
    bar_x = 248
    bar_max_w = 270
    row_y0 = 224
    row_h = 28
    for idx, item in enumerate(top12):
        y = row_y0 + idx * row_h
        vendor_short = item["vendorName"] or "(Blank Vendor)"
        if len(vendor_short) > 22:
            vendor_short = vendor_short[:21] + "…"
        label = f'{item["contractId"]} · {vendor_short}'
        color = "#dc2626" if item["inPriorFiveLeads"] else "#f97316"
        # Use sqrt scale with linear note so C265 ($24.6M) does not crush $1M-$6M bars
        bw = max(6.0, (item["overrunUsd"] ** 0.5) / (max_ov ** 0.5) * bar_max_w)
        lines.append(f'<text x="{bar_x - 8}" y="{y + 14}" text-anchor="end" font-size="11" fill="#1e293b">{html.escape(label)}</text>')
        lines.append(f'<rect x="{bar_x}" y="{y + 2}" width="{bw:.1f}" height="17" rx="3" fill="{color}"/>')
        dept_tag = " [blank dept]" if not item["department"] else ""
        val_txt = f'+{money(item["overrunUsd"])} ({item["spentPctOfCeiling"]:.0f}%){dept_tag}'
        lines.append(f'<text x="{bar_x + bw + 6:.1f}" y="{y + 14}" font-size="10.5" font-weight="600" fill="#334155">{html.escape(val_txt)}</text>')

    lines.append('<text x="36" y="576" font-size="10" fill="#64748b">Bar widths use square-root scale for readability across $0.75M–$24.59M; exact dollar overruns and % of ceiling labeled.</text>')

    # Divider
    lines.append('<line x1="652" y1="170" x2="652" y2="578" stroke="#e2e8f0" stroke-width="1"/>')

    # Right panel: Blank-vendor contracts
    lines.append('<text x="676" y="184" font-size="14" font-weight="700" fill="#0f172a">Untraceable Blank-Vendor Contracts (N = 14)</text>')
    lines.append('<rect x="676" y="194" width="11" height="11" rx="2" fill="#cbd5e1"/>')
    lines.append('<text x="692" y="204" font-size="11" fill="#475569">Authorized value ($129.15M)</text>')
    lines.append('<rect x="854" y="194" width="11" height="11" rx="2" fill="#2563eb"/>')
    lines.append('<text x="870" y="204" font-size="11" fill="#475569">Spent with no named payee ($29.49M)</text>')

    top_bv = blank_vendors[:10]
    max_bv = max(x["authorizedUsd"] for x in top_bv) if top_bv else 1.0
    rx = 836
    rmax = 165
    for idx, item in enumerate(top_bv):
        y = row_y0 + idx * 33
        title_short = item["title"].strip()
        if len(title_short) > 20:
            title_short = title_short[:19] + "…"
        label = f'{item["contractId"]} · {title_short}'
        w_auth = max(4.0, (item["authorizedUsd"] / max_bv) * rmax)
        w_spent = max(0.0, (item["spentUsd"] / max_bv) * rmax)
        lines.append(f'<text x="{rx - 8}" y="{y + 15}" text-anchor="end" font-size="10.5" fill="#1e293b">{html.escape(label)}</text>')
        lines.append(f'<rect x="{rx}" y="{y + 2}" width="{w_auth:.1f}" height="18" rx="3" fill="#cbd5e1"/>')
        if w_spent > 0.5:
            lines.append(f'<rect x="{rx}" y="{y + 2}" width="{max(3.0, w_spent):.1f}" height="18" rx="3" fill="#2563eb"/>')
        txt = f'{money(item["spentUsd"])} / {money(item["authorizedUsd"])}'
        lines.append(f'<text x="{rx + w_auth + 6:.1f}" y="{y + 15}" font-size="10" fill="#334155">{html.escape(txt)}</text>')

    lines.append('<text x="676" y="562" font-size="10.5" fill="#475569">Includes 5 separate $3.00M IT HP laptop/desktop lease contracts</text>')
    lines.append('<text x="676" y="576" font-size="10.5" fill="#475569">(C1932, C2142, C2381, C2618, C2915) with $4.32M spent &amp; no vendor.</text>')

    # Footer
    lines.append('<text x="36" y="604" font-size="10" fill="#94a3b8">Source: City of San Diego Open Data (goods_and_services_contract_spend_datasd.csv) · Statistical flags are leads for records review, not legal findings of wrongdoing.</text>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main() -> None:
    csv_path, input_meta = load_input_path()
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    seen_ids: set[str] = set()
    duplicate_ids: list[str] = []
    arithmetic_mismatches: list[dict] = []
    negative_value_rows = 0
    negative_spend_rows = 0
    zero_value_positive_spend = 0
    zero_spend_contracts = 0

    total_authorized = 0.0
    total_spent = 0.0
    named_vendor_authorized = 0.0
    named_vendor_spent = 0.0
    named_vendor_count = 0

    overruns: list[dict] = []
    blank_vendors: list[dict] = []
    blank_depts: list[dict] = []
    dept_overrun_totals: dict[str, dict] = defaultdict(lambda: {"count": 0, "overrunUsd": 0.0, "spentUsd": 0.0})

    for row in rows:
        cid = (row.get("ARIBA_PARENT_CONTRACT") or "").strip()
        if cid in seen_ids:
            duplicate_ids.append(cid)
        seen_ids.add(cid)

        dept = (row.get("CONTRACT_DEPARTMENT_NAME") or "").strip()
        vendor = (row.get("CONTRACT_VENDOR_NAME") or "").strip()
        title = (row.get("CONTRACT_TITLE") or "").strip()
        sourcing = (row.get("SOURCING_EVENT_NUMBER") or "").strip()
        start_dt = (row.get("CONTRACT_START_DATE") or "").strip()
        exp_dt = (row.get("CONTRACT_EXPIRATION_DATE") or "").strip()

        tv = float(row.get("TOTAL_CONTRACT_VALUE") or 0.0)
        sv = float(row.get("CONTRACT_SPENT_VALUE") or 0.0)
        rv = float(row.get("REMAINING_CONTRACT_VALUE") or 0.0)

        if tv < 0:
            negative_value_rows += 1
        if sv < 0:
            negative_spend_rows += 1
        if tv == 0 and sv > 0:
            zero_value_positive_spend += 1
        if sv == 0:
            zero_spend_contracts += 1
        if abs((tv - sv) - rv) > 0.02:
            arithmetic_mismatches.append({
                "contractId": cid,
                "authorizedUsd": round(tv, 2),
                "spentUsd": round(sv, 2),
                "remainingUsd": round(rv, 2),
                "diffUsd": round((tv - sv) - rv, 2),
            })

        total_authorized += tv
        total_spent += sv

        if vendor:
            named_vendor_count += 1
            named_vendor_authorized += tv
            named_vendor_spent += sv
        else:
            blank_vendors.append({
                "contractId": cid,
                "department": dept,
                "sourcingEvent": sourcing,
                "title": title,
                "startDate": start_dt,
                "expirationDate": exp_dt,
                "authorizedUsd": round(tv, 2),
                "spentUsd": round(sv, 2),
                "remainingUsd": round(rv, 2),
            })

        if not dept:
            blank_depts.append({
                "contractId": cid,
                "vendorName": vendor,
                "sourcingEvent": sourcing,
                "title": title,
                "startDate": start_dt,
                "expirationDate": exp_dt,
                "authorizedUsd": round(tv, 2),
                "spentUsd": round(sv, 2),
                "overrunUsd": round(max(0.0, sv - tv), 2),
            })

        if tv > 0 and sv > tv:
            ov = sv - tv
            pct = (sv / tv) * 100.0
            rec = {
                "contractId": cid,
                "vendorName": vendor,
                "department": dept,
                "sourcingEvent": sourcing,
                "title": title,
                "startDate": start_dt,
                "expirationDate": exp_dt,
                "authorizedUsd": round(tv, 2),
                "spentUsd": round(sv, 2),
                "overrunUsd": round(ov, 2),
                "spentPctOfCeiling": round(pct, 2),
                "inPriorFiveLeads": cid in KNOWN_FIVE_LEADS,
            }
            overruns.append(rec)
            dk = dept or "(Blank Department)"
            dept_overrun_totals[dk]["count"] += 1
            dept_overrun_totals[dk]["overrunUsd"] += ov
            dept_overrun_totals[dk]["spentUsd"] += sv

    overruns.sort(key=lambda x: (-x["overrunUsd"], x["contractId"]))
    blank_vendors.sort(key=lambda x: (-x["authorizedUsd"], x["contractId"]))
    blank_depts.sort(key=lambda x: (-x["spentUsd"], x["contractId"]))

    prior5_overruns = [x for x in overruns if x["inPriorFiveLeads"]]
    new_overruns = [x for x in overruns if not x["inPriorFiveLeads"]]
    overruns_gt_1m = [x for x in overruns if x["overrunUsd"] >= 1_000_000.0]
    new_overruns_gt_1m = [x for x in new_overruns if x["overrunUsd"] >= 1_000_000.0]
    exact_3m_overruns = [x for x in overruns if abs(x["authorizedUsd"] - 3_000_000.0) < 0.01]
    hp_blank_leases = [x for x in blank_vendors if "hp " in x["title"].lower() and abs(x["authorizedUsd"] - 3_000_000.0) < 0.01]

    totals = {
        "totalContracts": len(rows),
        "uniqueContractIds": len(seen_ids),
        "totalAuthorizedUsd": round(total_authorized, 2),
        "totalSpentUsd": round(total_spent, 2),
        "utilizationPct": round((total_spent / total_authorized) * 100.0, 2) if total_authorized else 0.0,
        "namedVendorContracts": named_vendor_count,
        "namedVendorShareContractsPct": round((named_vendor_count / len(rows)) * 100.0, 2),
        "namedVendorAuthorizedUsd": round(named_vendor_authorized, 2),
        "namedVendorSpentUsd": round(named_vendor_spent, 2),
        "namedVendorShareSpentPct": round((named_vendor_spent / total_spent) * 100.0, 2) if total_spent else 0.0,
        "blankVendorContracts": len(blank_vendors),
        "blankVendorAuthorizedUsd": round(sum(x["authorizedUsd"] for x in blank_vendors), 2),
        "blankVendorSpentUsd": round(sum(x["spentUsd"] for x in blank_vendors), 2),
        "blankDepartmentContracts": len(blank_depts),
        "blankDepartmentAuthorizedUsd": round(sum(x["authorizedUsd"] for x in blank_depts), 2),
        "blankDepartmentSpentUsd": round(sum(x["spentUsd"] for x in blank_depts), 2),
        "overrunContracts": len(overruns),
        "overrunShareContractsPct": round((len(overruns) / len(rows)) * 100.0, 2),
        "overrunAuthorizedUsd": round(sum(x["authorizedUsd"] for x in overruns), 2),
        "overrunSpentUsd": round(sum(x["spentUsd"] for x in overruns), 2),
        "overrunTotalUsd": round(sum(x["overrunUsd"] for x in overruns), 2),
        "priorFiveLeadsCount": len(prior5_overruns),
        "priorFiveLeadsOverrunUsd": round(sum(x["overrunUsd"] for x in prior5_overruns), 2),
        "newlySurfacedOverrunsCount": len(new_overruns),
        "newlySurfacedOverrunUsd": round(sum(x["overrunUsd"] for x in new_overruns), 2),
        "overrunsGe1MCount": len(overruns_gt_1m),
        "newlySurfacedOverrunsGe1MCount": len(new_overruns_gt_1m),
        "exact3MCeilingOverrunsCount": len(exact_3m_overruns),
        "exact3MCeilingOverrunsUsd": round(sum(x["overrunUsd"] for x in exact_3m_overruns), 2),
        "hpBlank3MLeaseCount": len(hp_blank_leases),
        "hpBlank3MLeaseAuthorizedUsd": round(sum(x["authorizedUsd"] for x in hp_blank_leases), 2),
        "hpBlank3MLeaseSpentUsd": round(sum(x["spentUsd"] for x in hp_blank_leases), 2),
    }

    integrity_and_nulls = {
        "duplicateContractIds": len(duplicate_ids),
        "arithmeticMismatchesOver2Cents": len(arithmetic_mismatches),
        "negativeAuthorizedRows": negative_value_rows,
        "negativeSpendRows": negative_spend_rows,
        "zeroValueWithPositiveSpendRows": zero_value_positive_spend,
        "zeroSpendDormantContracts": zero_spend_contracts,
        "zeroSpendSharePct": round((zero_spend_contracts / len(rows)) * 100.0, 2),
        "blankVendorOverrunsCount": sum(1 for x in overruns if not x["vendorName"]),
    }

    by_dept_overruns = [
        {
            "department": k,
            "count": v["count"],
            "overrunUsd": round(v["overrunUsd"], 2),
            "spentUsd": round(v["spentUsd"], 2),
        }
        for k, v in sorted(dept_overrun_totals.items(), key=lambda kv: (-kv[1]["overrunUsd"], kv[0]))
    ]

    result = {
        "schemaVersion": "1.0",
        "frontier": "san-diego-audit",
        "input": {
            "canonicalId": input_meta.get("canonicalId"),
            "sha256": input_meta.get("sha256"),
        },
        "summary": totals,
        "integrityAndNulls": integrity_and_nulls,
        "overrunsByDepartment": by_dept_overruns,
        "overruns": overruns,
        "blankVendorContracts": blank_vendors,
        "blankDepartmentContracts": blank_depts,
    }

    out = Path("/out")
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    with (out / "overruns.csv").open("w", encoding="utf-8", newline="") as f:
        fields = [
            "contractId", "vendorName", "department", "sourcingEvent", "startDate",
            "expirationDate", "authorizedUsd", "spentUsd", "overrunUsd",
            "spentPctOfCeiling", "inPriorFiveLeads", "title",
        ]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(overruns)

    with (out / "blank_vendors.csv").open("w", encoding="utf-8", newline="") as f:
        fields = [
            "contractId", "department", "sourcingEvent", "startDate",
            "expirationDate", "authorizedUsd", "spentUsd", "remainingUsd", "title",
        ]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(blank_vendors)

    (out / "overruns-and-payees.svg").write_text(
        render_svg(overruns, blank_vendors, totals),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
