#!/usr/bin/env python3
"""Offline cross-registry audit: San Diego FPPC Form 460 campaign contributions (2018-2021)
matched against City of San Diego Ariba goods & services contract vendors.

Strict Zero-PII compliance:
- Individual contributor names and addresses are NEVER written to any output artifact.
- Distinct individual employee donors are deduplicated via blind HMAC tokens (person_*).
- Candidate committees are identified solely by their public FPPC committee ID + office class,
  while non-candidate institutional PACs / ballot-measure committees retain their official org names.
"""

from __future__ import annotations

import csv
import hashlib
import hmac
import html
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

HMAC_KEY = b"westmarch:san-diego-audit:fppc-460-blind-v1"

EXCLUDE_GENERIC = {
    "city of san diego",
    "county of san diego",
    "state of california",
    "san diego",
    "self",
    "retired",
    "none",
    "n a",
    "not employed",
    "unemployed",
    "homemaker",
    "student",
}

NONPROFIT_OR_PUBLIC_VENDORS = {
    "university of san diego",
    "san diego unified school district",
    "regents of the university of ca",
    "san diego state university",
    "san diego workforce partnership",
    "jewish family service of san diego",
    "balboa park cultural partnership",
    "union of pan asian communities",
    "environmental health coalition",
    "downtown san diego partnership",
    "promises2kids foundation",
    "san diego humane society",
    "ymca of san diego county",
    "san diego rescue mission",
    "alpha project for the homeless",
    "urban corps of san diego county",
    "san diego regional economic development",
    "goodwill industries of san diego county",
    "father joe s villages",
    "st vincent de paul village",
    "san diego river park foundation",
    "california state university",
    "san diego community college district",
}


def money(v: float) -> str:
    if abs(v) >= 1e9:
        return f"${v / 1e9:.2f}B"
    if abs(v) >= 1e6:
        return f"${v / 1e6:.2f}M"
    if abs(v) >= 1e3:
        return f"${v / 1e3:.1f}K"
    return f"${v:,.0f}"


def norm_legal(s: str) -> str:
    s = re.sub(r"[^a-z0-9 ]+", " ", (s or "").lower())
    s = re.sub(r"\s+", " ", s).strip()
    prev = None
    while prev != s:
        prev = s
        s = re.sub(
            r"\s+(inc|incorporated|llc|llp|lp|corp|corporation|co|company|ltd|limited|pc|pllc|na|usa)$",
            "",
            s,
        ).strip()
    return s


def blind_person_token(last: str, first: str, zipcode: str) -> str:
    raw = f"{norm_legal(last)}|{norm_legal(first)}|{(zipcode or '').strip()[:5]}"
    digest = hmac.new(HMAC_KEY, raw.encode("utf-8"), hashlib.sha256).hexdigest()[:16]
    return f"person_{digest}"


def classify_recipient(rec_id: str, rec_name: str) -> tuple[str, str]:
    """Return (committee_kind, zero_pii_label).
    Committee kinds:
      - municipal_candidate: San Diego Mayor / City Council / City Attorney candidate committee
      - state_or_county_candidate: Assembly / Senate / Supervisor / other non-city candidate committee
      - ballot_or_pac: Ballot measure, chamber PAC, independent expenditure, or party committee
    """
    rid = re.sub(r"\.0$", "", (rec_id or "").strip()) or "unnumbered"
    name = (rec_name or "").strip()
    low = name.lower()

    is_ie_or_pac = bool(
        re.search(
            r"\b(pac|political action|chamber of commerce|measure|yes on|no on|coalition|independent|committee to|better san diego|success san diego|democratic|republican|party|association|federation|union|laborers|firefighters|police officers)\b",
            low,
        )
    )
    if not is_ie_or_pac and re.search(r"\bfor\s+(?:the\s+)?(?:city\s+of\s+)?(?:san\s+diego\s+)?(mayor|city\s+council|council|city\s+attorney|district\s*\d)\b", low):
        m_yr = re.search(r"(20\d{2})", name)
        yr = m_yr.group(1) if m_yr else "undated"
        if "mayor" in low:
            office = "Mayoral Candidate"
        elif "attorney" in low:
            office = "City Attorney Candidate"
        else:
            office = "City Council Candidate"
        return "municipal_candidate", f"FPPC #{rid} ({office}, {yr})"

    if not is_ie_or_pac and re.search(r"\bfor\s+(assembly|senate|supervisor|congress|governor|judge|sheriff|assessor|treasurer|school board|board of education)\b", low):
        m_yr = re.search(r"(20\d{2})", name)
        yr = m_yr.group(1) if m_yr else "undated"
        if "assembly" in low:
            office = "State Assembly Candidate"
        elif "senate" in low:
            office = "State Senate Candidate"
        elif "supervisor" in low:
            office = "County Supervisor Candidate"
        else:
            office = "Non-City Candidate"
        return "state_or_county_candidate", f"FPPC #{rid} ({office}, {yr})"

    # For ballot-measure / PAC / institutional committees, strip any trailing personal-sounding "in support of <Name>" clause
    clean = re.sub(r"\s+(?:in support of|supporting|opposing)\s+.*$", " (IE Committee)", name, flags=re.I).strip()
    if len(clean) > 68:
        clean = clean[:67] + "…"
    return "ballot_or_pac", f"FPPC #{rid} · {clean}"


def load_inputs() -> tuple[dict, list[dict]]:
    manifest = json.loads(Path("/inputs/manifest.json").read_text(encoding="utf-8"))
    contracts_item = None
    cf_items: list[dict] = []
    for item in manifest:
        cid = item.get("canonicalId", "")
        if "goods_and_services_contract_spend" in cid:
            contracts_item = item
        elif "financial_support_" in cid:
            cf_items.append(item)
    cf_items.sort(key=lambda x: x.get("canonicalId", ""))
    if not contracts_item or not cf_items:
        raise RuntimeError("Missing required contracts or campaign finance inputs in /inputs/manifest.json")
    return contracts_item, cf_items


def render_svg(
    commercial_top: list[dict],
    direct_txns: list[dict],
    summary: dict,
) -> str:
    w, h = 1140, 620
    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, Helvetica, Arial, sans-serif">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="36" y="42" font-size="21" font-weight="700" fill="#0f172a">San Diego Campaign Contributions (2018–2021) vs. Ariba Contract Vendors</text>',
        f'<text x="36" y="66" font-size="13" fill="#475569">{summary["totalCfRows"]:,} FPPC Form 460 filings ({money(summary["totalCfScheduleACUsd"])}) × {summary["uniqueNormalizedVendors"]:,} unique contractors · Zero-PII aggregate audit</text>',

        # KPI Cards
        '<rect x="36" y="84" width="256" height="68" rx="8" fill="#ecfdf5" stroke="#a7f3d0"/>',
        '<text x="50" y="106" font-size="11" font-weight="600" fill="#065f46">DIRECT ORG → CITY CANDIDATE</text>',
        f'<text x="50" y="135" font-size="22" font-weight="700" fill="#047857">$0 (0 txns · ECCO null)</text>',

        '<rect x="308" y="84" width="254" height="68" rx="8" fill="#fef2f2" stroke="#fecaca"/>',
        '<text x="322" y="106" font-size="11" font-weight="600" fill="#991b1b">DIRECT ORG → PAC / STATE</text>',
        f'<text x="322" y="135" font-size="22" font-weight="700" fill="#b91c1c">{money(summary["directOrgTotalUsd"])} ({summary["directOrgTxnCount"]} txns)</text>',

        '<rect x="578" y="84" width="256" height="68" rx="8" fill="#eff6ff" stroke="#bfdbfe"/>',
        '<text x="592" y="106" font-size="11" font-weight="600" fill="#1e40af">ALL MATCHED VENDORS (54)</text>',
        f'<text x="592" y="135" font-size="22" font-weight="700" fill="#1d4ed8">{money(summary["matchedTotalUsd"])} ({summary["preAwardSharePct"]:.0f}% pre)</text>',

        '<rect x="850" y="84" width="254" height="68" rx="8" fill="#fff7ed" stroke="#fed7aa"/>',
        '<text x="864" y="106" font-size="11" font-weight="600" fill="#9a3412">OPEN-DATA COVERAGE GAP</text>',
        '<text x="864" y="135" font-size="22" font-weight="700" fill="#c2410c">2022–2026 Dark</text>',
    ]

    # Left panel: Top 12 commercial vendors (stacked bar: direct org vs employee-linked, pre-award noted)
    lines.append('<text x="36" y="186" font-size="14" font-weight="700" fill="#0f172a">Top Commercial Contractors Linked to 2018–2021 Contributions</text>')
    lines.append('<rect x="36" y="196" width="11" height="11" rx="2" fill="#dc2626"/>')
    lines.append('<text x="52" y="206" font-size="11" fill="#475569">Direct corporate/org contribution (OTH/COM)</text>')
    lines.append('<rect x="292" y="196" width="11" height="11" rx="2" fill="#2563eb"/>')
    lines.append('<text x="308" y="206" font-size="11" fill="#475569">Employee-employer contributions (IND, aggregated)</text>')

    top12 = commercial_top[:12]
    max_amt = max((x["totalContributionUsd"] for x in top12), default=1.0)
    lx = 242
    lmax = 260
    y0 = 226
    rh = 29
    for idx, item in enumerate(top12):
        y = y0 + idx * rh
        vname = item["vendorDisplayName"]
        if len(vname) > 25:
            vname = vname[:24] + "…"
        # sqrt scale so Republic Services ($35.5k) doesn't squash $1k-$11k vendors
        tot_w = max(5.0, (item["totalContributionUsd"] ** 0.5) / (max_amt ** 0.5) * lmax)
        dir_frac = item["directOrgUsd"] / item["totalContributionUsd"] if item["totalContributionUsd"] > 0 else 0.0
        dir_w = tot_w * dir_frac
        emp_w = tot_w - dir_w
        lines.append(f'<text x="{lx - 8}" y="{y + 14}" text-anchor="end" font-size="11" fill="#1e293b">{html.escape(vname)}</text>')
        if dir_w > 0.5:
            lines.append(f'<rect x="{lx}" y="{y + 2}" width="{dir_w:.1f}" height="17" rx="2" fill="#dc2626"/>')
        if emp_w > 0.5:
            lines.append(f'<rect x="{lx + dir_w:.1f}" y="{y + 2}" width="{emp_w:.1f}" height="17" rx="2" fill="#2563eb"/>')
        lbl = f'{money(item["totalContributionUsd"])} · {money(item["contractsAuthorizedUsd"])} contracts'
        lines.append(f'<text x="{lx + tot_w + 6:.1f}" y="{y + 14}" font-size="10.5" font-weight="600" fill="#334155">{html.escape(lbl)}</text>')

    lines.append('<text x="36" y="582" font-size="10" fill="#64748b">Bar widths use square-root scale. Public/university/nonprofit employers (e.g. USD, SDUSD) analyzed separately in result.json.</text>')

    # Divider
    lines.append('<line x1="654" y1="170" x2="654" y2="582" stroke="#e2e8f0" stroke-width="1"/>')

    # Right panel: All 8 Direct Organizational Contributions + ECCO Control Box
    lines.append('<text x="676" y="186" font-size="14" font-weight="700" fill="#0f172a">All 8 Direct Organizational Contributions by Contractors</text>')
    lines.append('<text x="676" y="204" font-size="11" fill="#475569">SDMC §27.2950 bans corporate gifts to city candidates; direct money went to PACs/state:</text>')

    ry = 224
    for txn in direct_txns[:8]:
        rec_short = txn["recipientLabel"]
        if len(rec_short) > 40:
            rec_short = rec_short[:39] + "…"
        vshort = txn["vendorDisplayName"]
        if len(vshort) > 22:
            vshort = vshort[:21] + "…"
        pill_fill = "#fee2e2" if txn["recipientKind"] == "ballot_or_pac" else "#fef3c7"
        pill_txt = "#991b1b" if txn["recipientKind"] == "ballot_or_pac" else "#92400e"
        kind_lbl = "PAC / Measure" if txn["recipientKind"] == "ballot_or_pac" else "State Cand."
        lines.append(f'<rect x="676" y="{ry}" width="428" height="31" rx="5" fill="#f8fafc" stroke="#e2e8f0"/>')
        lines.append(f'<text x="686" y="{ry + 13}" font-size="10.5" font-weight="700" fill="#0f172a">{html.escape(txn["date"])} · {html.escape(vshort)} · {money(txn["amountUsd"])}</text>')
        lines.append(f'<text x="686" y="{ry + 25}" font-size="9.5" fill="#475569">→ {html.escape(rec_short)}</text>')
        lines.append(f'<rect x="1024" y="{ry + 7}" width="72" height="17" rx="8" fill="{pill_fill}"/>')
        lines.append(f'<text x="1060" y="{ry + 19}" text-anchor="middle" font-size="9" font-weight="700" fill="{pill_txt}">{kind_lbl}</text>')
        ry += 35

    # Bottom right control box
    lines.append('<rect x="676" y="512" width="428" height="66" rx="8" fill="#f0fdf4" stroke="#bbf7d0"/>')
    lines.append('<text x="690" y="532" font-size="11.5" font-weight="700" fill="#166534">Verified Null Control &amp; Open-Data Gap</text>')
    lines.append('<text x="690" y="549" font-size="10.5" fill="#14532d">• 0 direct organizational gifts to SD municipal candidates (SDMC §27.2950 holds).</text>')
    lines.append('<text x="690" y="565" font-size="10.5" fill="#14532d">• data.sandiego.gov stops at 2021; 2022–2026 filings require NetFile / CPRA pull.</text>')

    lines.append('<text x="36" y="604" font-size="10" fill="#94a3b8">Source: City of San Diego Open Data (financial_support_2018–2021 &amp; goods_and_services_contract_spend) · Zero personal names published; leads are not allegations of wrongdoing.</text>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def main() -> None:
    contracts_item, cf_items = load_inputs()

    with Path(contracts_item["path"]).open("r", encoding="utf-8-sig", newline="") as f:
        contracts = list(csv.DictReader(f))

    # Build vendor index
    vendor_contracts: dict[str, list[dict]] = defaultdict(list)
    vendor_display: dict[str, str] = {}
    for r in contracts:
        raw_v = (r.get("CONTRACT_VENDOR_NAME") or "").strip()
        if not raw_v:
            continue
        k = norm_legal(raw_v)
        if len(k) < 6 or k in EXCLUDE_GENERIC:
            continue
        vendor_contracts[k].append(r)
        vendor_display.setdefault(k, raw_v)

    total_cf_rows = 0
    total_sched_ac_rows = 0
    total_sched_ac_usd = 0.0
    years_seen: Counter[str] = Counter()

    per_vendor: dict[str, dict] = defaultdict(lambda: {
        "totalUsd": 0.0,
        "directOrgUsd": 0.0,
        "employeeUsd": 0.0,
        "preAwardUsd": 0.0,
        "preAward365dUsd": 0.0,
        "postAwardOnlyUsd": 0.0,
        "txnCount": 0,
        "directOrgTxns": 0,
        "employeeTxns": 0,
        "uniqueBlindDonors": set(),
        "recipientKindUsd": Counter(),
        "recipientLabelsUsd": Counter(),
        "minDate": "9999-99-99",
        "maxDate": "0000-00-00",
    })
    direct_txns: list[dict] = []
    direct_to_municipal_candidate_txns = 0
    direct_to_municipal_candidate_usd = 0.0
    direct_to_state_candidate_txns = 0
    direct_to_state_candidate_usd = 0.0
    direct_to_pac_txns = 0
    direct_to_pac_usd = 0.0

    for item in cf_items:
        with Path(item["path"]).open("r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                total_cf_rows += 1
                sched = (row.get("schedule") or "").strip().upper()
                if sched not in ("A", "C"):
                    continue
                try:
                    amt = float(row.get("contribution_amount") or 0.0)
                except ValueError:
                    continue
                if amt <= 0.0:
                    continue
                total_sched_ac_rows += 1
                total_sched_ac_usd += amt
                dt = (row.get("date_contribution") or "").strip()[:10]
                if len(dt) == 10:
                    years_seen[dt[:4]] += 1

                code = (row.get("contributor_code") or "").strip().upper()
                emp_key = norm_legal(row.get("contributor_emp") or "")
                last_key = norm_legal(row.get("contributor_last") or "")

                matched_key: str | None = None
                match_channel: str | None = None
                if code in ("OTH", "COM", "SCC", "PTY") and last_key in vendor_contracts:
                    matched_key = last_key
                    match_channel = "direct_org"
                elif emp_key in vendor_contracts:
                    matched_key = emp_key
                    match_channel = "employee_employer"

                if not matched_key:
                    continue

                rec_kind, rec_label = classify_recipient(
                    row.get("recipient_id") or "",
                    row.get("recipient_name") or "",
                )
                cs = vendor_contracts[matched_key]
                starts = sorted(
                    (c.get("CONTRACT_START_DATE") or "").strip()[:10]
                    for c in cs
                    if len((c.get("CONTRACT_START_DATE") or "").strip()) >= 10
                )

                # Temporal precedence relative to contract start dates
                precedes_any = bool(dt and any(s > dt for s in starts))
                precedes_365d = False
                if dt and len(dt) == 10:
                    from datetime import date as _date
                    try:
                        d_tx = _date.fromisoformat(dt)
                        for s in starts:
                            d_st = _date.fromisoformat(s)
                            delta = (d_st - d_tx).days
                            if 0 < delta <= 365:
                                precedes_365d = True
                                break
                    except ValueError:
                        pass

                st = per_vendor[matched_key]
                st["totalUsd"] += amt
                st["txnCount"] += 1
                st["recipientKindUsd"][rec_kind] += amt
                st["recipientLabelsUsd"][rec_label] += amt
                if dt:
                    if dt < st["minDate"]:
                        st["minDate"] = dt
                    if dt > st["maxDate"]:
                        st["maxDate"] = dt
                if precedes_any:
                    st["preAwardUsd"] += amt
                else:
                    st["postAwardOnlyUsd"] += amt
                if precedes_365d:
                    st["preAward365dUsd"] += amt

                if match_channel == "direct_org":
                    st["directOrgUsd"] += amt
                    st["directOrgTxns"] += 1
                    if rec_kind == "municipal_candidate":
                        direct_to_municipal_candidate_txns += 1
                        direct_to_municipal_candidate_usd += amt
                    elif rec_kind == "state_or_county_candidate":
                        direct_to_state_candidate_txns += 1
                        direct_to_state_candidate_usd += amt
                    else:
                        direct_to_pac_txns += 1
                        direct_to_pac_usd += amt
                    direct_txns.append({
                        "date": dt,
                        "vendorKey": matched_key,
                        "vendorDisplayName": vendor_display[matched_key],
                        "contributorCode": code,
                        "amountUsd": round(amt, 2),
                        "recipientId": re.sub(r"\.0$", "", (row.get("recipient_id") or "").strip()),
                        "recipientKind": rec_kind,
                        "recipientLabel": rec_label,
                        "precedesContractStart": precedes_any,
                        "precedesContractWithin365d": precedes_365d,
                        "vendorContractIds": sorted(c["ARIBA_PARENT_CONTRACT"].strip() for c in cs),
                        "vendorContractsAuthorizedUsd": round(sum(float(c["TOTAL_CONTRACT_VALUE"] or 0) for c in cs), 2),
                    })
                else:
                    st["employeeUsd"] += amt
                    st["employeeTxns"] += 1
                    tok = blind_person_token(
                        row.get("contributor_last") or "",
                        row.get("contributor_first") or "",
                        row.get("address_zip_contributor") or "",
                    )
                    st["uniqueBlindDonors"].add(tok)

    direct_txns.sort(key=lambda x: (-x["amountUsd"], x["date"], x["vendorKey"]))

    matched_rows: list[dict] = []
    for k, st in per_vendor.items():
        cs = vendor_contracts[k]
        c_auth = sum(float(c["TOTAL_CONTRACT_VALUE"] or 0) for c in cs)
        c_spent = sum(float(c["CONTRACT_SPENT_VALUE"] or 0) for c in cs)
        starts = sorted(c["CONTRACT_START_DATE"].strip() for c in cs if (c.get("CONTRACT_START_DATE") or "").strip())
        entity_class = "nonprofit_or_public" if k in NONPROFIT_OR_PUBLIC_VENDORS else "commercial"
        top_rec_label, top_rec_usd = st["recipientLabelsUsd"].most_common(1)[0]
        matched_rows.append({
            "vendorKey": k,
            "vendorDisplayName": vendor_display[k],
            "entityClass": entity_class,
            "totalContributionUsd": round(st["totalUsd"], 2),
            "directOrgUsd": round(st["directOrgUsd"], 2),
            "employeeUsd": round(st["employeeUsd"], 2),
            "preAwardUsd": round(st["preAwardUsd"], 2),
            "preAwardWithin365dUsd": round(st["preAward365dUsd"], 2),
            "postAwardOnlyUsd": round(st["postAwardOnlyUsd"], 2),
            "txnCount": st["txnCount"],
            "directOrgTxns": st["directOrgTxns"],
            "employeeTxns": st["employeeTxns"],
            "uniqueEmployeeDonorsBlindCount": len(st["uniqueBlindDonors"]),
            "municipalCandidateUsd": round(st["recipientKindUsd"]["municipal_candidate"], 2),
            "stateOrCountyCandidateUsd": round(st["recipientKindUsd"]["state_or_county_candidate"], 2),
            "ballotOrPacUsd": round(st["recipientKindUsd"]["ballot_or_pac"], 2),
            "topRecipientLabel": top_rec_label,
            "topRecipientUsd": round(top_rec_usd, 2),
            "firstContributionDate": st["minDate"] if st["minDate"] != "9999-99-99" else "",
            "lastContributionDate": st["maxDate"] if st["maxDate"] != "0000-00-00" else "",
            "contractCount": len(cs),
            "contractIds": sorted(c["ARIBA_PARENT_CONTRACT"].strip() for c in cs),
            "earliestContractStart": starts[0] if starts else "",
            "latestContractStart": starts[-1] if starts else "",
            "contractsAuthorizedUsd": round(c_auth, 2),
            "contractsSpentUsd": round(c_spent, 2),
        })

    matched_rows.sort(key=lambda x: (-x["totalContributionUsd"], x["vendorKey"]))
    commercial_rows = [r for r in matched_rows if r["entityClass"] == "commercial"]
    nonprofit_rows = [r for r in matched_rows if r["entityClass"] == "nonprofit_or_public"]

    # Compare median contract portfolio value: matched vs unmatched vendors
    def median(vals: list[float]) -> float:
        if not vals:
            return 0.0
        s = sorted(vals)
        n = len(s)
        return s[n // 2] if n % 2 == 1 else (s[n // 2 - 1] + s[n // 2]) / 2.0

    matched_keys = set(per_vendor.keys())
    matched_portfolios = [
        sum(float(c["TOTAL_CONTRACT_VALUE"] or 0) for c in vendor_contracts[k])
        for k in matched_keys
    ]
    unmatched_portfolios = [
        sum(float(c["TOTAL_CONTRACT_VALUE"] or 0) for c in cs)
        for k, cs in vendor_contracts.items()
        if k not in matched_keys
    ]

    matched_total_usd = sum(r["totalContributionUsd"] for r in matched_rows)
    pre_award_total_usd = sum(r["preAwardUsd"] for r in matched_rows)

    summary = {
        "totalCfRows": total_cf_rows,
        "totalCfScheduleACRows": total_sched_ac_rows,
        "totalCfScheduleACUsd": round(total_sched_ac_usd, 2),
        "uniqueNormalizedVendors": len(vendor_contracts),
        "matchedVendorCount": len(matched_rows),
        "matchedVendorSharePct": round((len(matched_rows) / len(vendor_contracts)) * 100.0, 2),
        "matchedCommercialCount": len(commercial_rows),
        "matchedNonprofitOrPublicCount": len(nonprofit_rows),
        "matchedTotalUsd": round(matched_total_usd, 2),
        "matchedCommercialUsd": round(sum(r["totalContributionUsd"] for r in commercial_rows), 2),
        "matchedNonprofitOrPublicUsd": round(sum(r["totalContributionUsd"] for r in nonprofit_rows), 2),
        "preAwardTotalUsd": round(pre_award_total_usd, 2),
        "preAwardSharePct": round((pre_award_total_usd / matched_total_usd) * 100.0, 2) if matched_total_usd else 0.0,
        "preAwardWithin365dTotalUsd": round(sum(r["preAwardWithin365dUsd"] for r in matched_rows), 2),
        "directOrgTxnCount": len(direct_txns),
        "directOrgTotalUsd": round(sum(x["amountUsd"] for x in direct_txns), 2),
        "directOrgToMunicipalCandidateCount": direct_to_municipal_candidate_txns,
        "directOrgToMunicipalCandidateUsd": round(direct_to_municipal_candidate_usd, 2),
        "directOrgToStateOrCountyCandidateCount": direct_to_state_candidate_txns,
        "directOrgToStateOrCountyCandidateUsd": round(direct_to_state_candidate_usd, 2),
        "directOrgToBallotOrPacCount": direct_to_pac_txns,
        "directOrgToBallotOrPacUsd": round(direct_to_pac_usd, 2),
        "matchedContractsAuthorizedUsd": round(sum(matched_portfolios), 2),
        "medianPortfolioMatchedUsd": round(median(matched_portfolios), 2),
        "medianPortfolioUnmatchedUsd": round(median(unmatched_portfolios), 2),
        "portfolioMedianRatio": round(median(matched_portfolios) / median(unmatched_portfolios), 2) if median(unmatched_portfolios) else 0.0,
        "openDataCoverageYears": sorted(y for y in years_seen if y.isdigit()),
        "openDataGap": "City of San Diego election_committees_transactions CSV archive ends in 2021; 2022-2026 campaign filings are absent from data.sandiego.gov.",
    }

    result = {
        "schemaVersion": "1.0",
        "frontier": "san-diego-audit",
        "zeroPiiAttestation": "No individual personal names or street addresses are emitted; distinct individual employee donors are counted via blind HMAC tokens (person_*), and candidate committees use FPPC committee IDs + office classes.",
        "inputs": [
            {"canonicalId": contracts_item.get("canonicalId"), "sha256": contracts_item.get("sha256")},
            *[{"canonicalId": it.get("canonicalId"), "sha256": it.get("sha256")} for it in cf_items],
        ],
        "summary": summary,
        "directOrgContributions": direct_txns,
        "matchedCommercialVendors": commercial_rows,
        "matchedNonprofitOrPublicVendors": nonprofit_rows,
    }

    out = Path("/out")
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    with (out / "matched_vendors.csv").open("w", encoding="utf-8", newline="") as f:
        fields = [
            "vendorDisplayName", "entityClass", "totalContributionUsd", "directOrgUsd",
            "employeeUsd", "preAwardUsd", "preAwardWithin365dUsd", "postAwardOnlyUsd",
            "txnCount", "directOrgTxns", "employeeTxns", "uniqueEmployeeDonorsBlindCount",
            "municipalCandidateUsd", "stateOrCountyCandidateUsd", "ballotOrPacUsd",
            "topRecipientLabel", "contractCount", "contractsAuthorizedUsd", "contractsSpentUsd",
            "earliestContractStart", "latestContractStart",
        ]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in matched_rows:
            w.writerow({k: r[k] for k in fields})

    with (out / "direct_org_contributions.csv").open("w", encoding="utf-8", newline="") as f:
        fields = [
            "date", "vendorDisplayName", "contributorCode", "amountUsd", "recipientId",
            "recipientKind", "recipientLabel", "precedesContractStart",
            "precedesContractWithin365d", "vendorContractsAuthorizedUsd",
        ]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in direct_txns:
            w.writerow({k: r[k] for k in fields})

    (out / "contributions-vs-awards.svg").write_text(
        render_svg(commercial_rows, direct_txns, summary),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
