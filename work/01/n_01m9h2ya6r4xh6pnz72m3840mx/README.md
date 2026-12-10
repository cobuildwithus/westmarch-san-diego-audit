# San Diego concurrent contract stacking below the $3M City Council approval cap (99 vendors, $586.66M peak concurrent value, 30.55× discontinuity)

Under San Diego Municipal Code §22.3208, goods-and-services contracts above **$3,000,000** require City Council ordinance approval, while awards at or below $3,000,000 can be executed administratively. Auditing all 1,552 Ariba parent contracts reveals **99 corporate/institutional vendors simultaneously holding multiple overlapping contracts each ≤$3M whose concurrent active value exceeds $3M** (summing **$586,655,066.19** in peak simultaneous authorization), including **55 single-department concurrent stackers** such as **Tevora Business Solutions Inc** (8 concurrent IT contracts peaking at $16.86M), **Brightview Landscape Service Inc** (3 concurrent exact-$3.00M Parks & Recreation contracts = $9.00M), **J A Momaney Services Inc** (3 × $3.00M Transportation = $9.00M), and **SHI International Corp** (3 × $3.00M IT = $9.00M). Citywide, **336 contracts sit in ($2.5M, $3.0M]** (299 at exact `$3,000,000.00` and 3 at `$2,999,999.00`) versus only **11 in ($3.0M, $3.5M]** — a **30.55× cliff** (one-sided binomial `log10(p) = -84.17`) that does not appear at round-number placebo thresholds ($2.0M = 1.14×, $4.0M = 1.00×).

---

## 1. What was found?

### A. Single-department concurrent stacking at/below $3,000,000 (55 vendors, $289.17M peak)

Using a sweep-line over exact `[CONTRACT_START_DATE, CONTRACT_EXPIRATION_DATE]` intervals (`0` contracts with missing or invalid dates among multi-contract vendors), we separated true **concurrent overlapping contracts** from sequential non-overlapping renewals. Across all 1,552 Ariba contracts:

- **131 vendors** hold ≥2 contracts each ≤$3M whose lifetime sum exceeds $3M.
- **32 of those 131 vendors** held **sequential, non-overlapping renewals only** and are excluded from concurrent stacking.
- **99 vendors** held **concurrently active** ≤$3M contracts summing above $3M on the same calendar date (**$586,655,066.19** combined peak concurrent value).
- **55 of the 99 vendors** achieved their peak concurrent total **entirely within a single city department** (**$289,173,162.69** combined peak).

Top concrete single-department concurrent stacking examples (all corporate entities, exact peak dates, contract IDs, and amounts):

| Corporate Vendor | Single Department | Peak Date | Concurrent Contracts (at exact $3M) | Peak Concurrent Value | Spend on Peak Contracts | Concurrent Contract IDs |
| :--- | :--- | :--- | ---: | ---: | ---: | :--- |
| Tevora Business Solutions Inc | Information Technology | 2023-09-05 | 8 (4 at $3M) | $16,864,411.55 | $10,938,959.55 | `C1909`, `C2205`, `C2207`, `C2212`, `C284`, `C1851` (+2) |
| Brightview Landscape Service Inc | Parks & Recreation | 2026-08-20 | 3 (3 at $3M) | $9,000,000.00 | $1,092,202.21 | `C2884`, `C2897`, `C3013` |
| J A Momaney Services Inc | Transportation | 2025-07-16 | 3 (3 at $3M) | $9,000,000.00 | $624,979.38 | `C2346`, `C2718`, `C2857` |
| SHI International Corp | Information Technology | 2024-06-05 | 3 (3 at $3M) | $9,000,000.00 | $4,778,179.76 | `C1468`, `C1515`, `C2403` |
| West Coast Arborists Inc | Parks & Recreation | 2023-10-31 | 3 (2 at $3M) | $7,000,000.00 | $2,181,504.50 | `C2256`, `C2257`, `C2235` |
| SWARCO McCain Inc | Transportation | 2023-01-03 | 3 (2 at $3M) | $6,797,700.00 | $4,581,034.89 | `C2070`, `C2073`, `C761` |
| Allied Managed Care Inc | Risk Management | 2024-06-20 | 4 (0 at $3M) | $6,662,099.00 | $0.00 | `C1058`, `C2474`, `C2471`, `C2476` |
| Bob Turners Crane Service Inc | All Departments | 2025-10-20 | 2 (2 at $3M) | $6,000,000.00 | $2,370,898.08 | `C1128`, `C2808` |
| CDW Government Inc | Information Technology | 2022-03-20 | 2 (2 at $3M) | $6,000,000.00 | $2,408,569.36 | `C1466`, `C1910` |
| Cart Mart Inc | Fleet Op & Energy | 2020-03-27 | 2 (2 at $3M) | $6,000,000.00 | $3,807,747.13 | `C1127`, `C402` |

Among multi-department stackers, **Aztec Landscaping Inc** peaked at 14 concurrent ≤$3M contracts on `2025-08-01` (**$25,394,769.12**, $15.66M spent), **Urban Corps of San Diego County** peaked at 10 contracts on `2025-01-24` (**$18,415,045.00**), **Treebeard Landscape Inc** peaked at 12 contracts on `2025-08-01` (**$17,904,038.85**), and **United Site Services of CA Inc** held 3 concurrent contracts on `2019-09-06` (`C1614` $3,000,000, `C702` $3,000,000, and `C98` **`$2,999,999.00`**) totaling **$8,999,999.00** ($7.38M spent).

### B. Exact-$2,999,999 awards, placebo discontinuity check, and post-cap overruns

- **Three contracts sit literally $1 under $3M (`$2,999,999.00`):** `C89` (Amazon Capital Services Inc, 2018-09-07 – 2023-09-06), `C98` (United Site Services of CA Inc, 2018-03-16 – 2023-03-15), and `C3000` (Meissner Commercial Real Estate, 2026-08-11 – 2026-12-31), plus `C3046` (Carahsoft Technology Corporation, **`$2,999,980.76`**, 2026-09-21 – 2027-12-31).
- **Placebo round-number control (`($T - $500k, $T]` vs `($T, $T + $500k]`):**
  - `$2.0M`: 58 below vs 51 above (**1.14×**, `log10(p) = -0.55`) — no cliff.
  - `$4.0M`: 16 below vs 16 above (**1.00×**, `log10(p) = -0.24`) — no cliff.
  - **`$3.0M` (SDMC §22.3208 cap):** **336 below** (299 at exact `$3,000,000.00`, 19.27% of all city contracts = $897.0M) vs **11 above** (**30.55×**, `log10(p) = -84.17`).
- **Post-cap overruns on exact-$3,000,000 contracts (5 contracts, +$3,914,852.62):** Five contracts initially capped at `$3,000,000.00` subsequently spent above $3M: `C189` (Cintas Corporation No 3, blank dept, $4.48M spent, +$1.48M), `C735` (VEOLIA WTS SERVICES USA INC, Public Utilities, $3.93M, +$926K), `C440` (Ocean Blue Environmental Srvces Inc, All Depts, $3.62M, +$617K), `C707` (Aztec Landscaping Inc, Public Utilities, $3.53M, +$527K), and `C75` (Landscapes USA Inc, Parks & Recreation, $3.36M, +$365K).

---

## 2. What might it suggest?

San Diego Municipal Code **§22.3208** and **City Charter §99** require City Council approval for goods-and-services contracts exceeding **$3,000,000** (or multi-year obligations beyond threshold). The 30.55× cliff strictly at $3.00M — absent at $2.0M and $4.0M — indicates that departments systematically size contracts at or just under the $3M administrative ceiling. When a single department simultaneously executes 3–8 overlapping ≤$3M contracts with the same vendor (e.g., IT with Tevora or SHI; Parks & Recreation with Brightview; Transportation with J A Momaney), aggregate commitments can reach $9M–$17M without consolidated Council review unless each solicitation was independently approved or legally distinct.

---

## 3. What could innocently explain it? (Plus nulls & exclusions)

- **Separate competitive solicitations for distinct geographies or scopes:** Landscape and tree-maintenance contractors (Brightview, Aztec, Treebeard, West Coast Arborists) often win separate competitive Maintenance Assessment District (MAD) or regional park bids that legitimately overlap in time.
- **Cooperative & software-reseller master agreements:** IT resellers (`SHI`, `Carahsoft`, `CDW`, `Tevora`) hold separate manufacturer-specific cooperative contracts (e.g., Cisco vs Microsoft vs Palo Alto Networks via NASPO/OMNIA) administered by IT under separate sourcing events.
- **Excluded nulls & negative controls:**
  - **32 multi-contract vendors** whose lifetime ≤$3M contracts summed >$3M never overlapped concurrently above $3M (pure sequential renewals) and were explicitly excluded from the 99 concurrent stackers.
  - **Allied Managed Care Inc** (`C1058`, `C2471`, `C2474`, `C2476`, $6.66M concurrent peak) shows **$0.00 actual spend** across all four contracts (dormant/zero-utilization control).
  - **Placebo round numbers ($2.0M and $4.0M)** show near-1.0× symmetry (1.14× and 1.00×), confirming the $3.0M spike is policy-threshold driven rather than general round-number preference.

---

## 4. How can a resident reproduce it?

1. **Pinned source URL:** `https://seshat.datasd.org/purchasing_contracting/goods_and_services_contract_spend_datasd.csv`
2. **Pinned SHA-256 digest:** `c673a52b0f1004190e87d1a909d322343a6b0bdc9db16b1ed194b6222ab42462`
3. **Offline replay:** Run `westmarch check work/01/n_01m9h2ya6r4xh6pnz72m3840mx` (executes `python3 -I /work/run.py` inside `--network=none` Docker image `python@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64`).
4. **Selection rules:**
   - Filter `0 < TOTAL_CONTRACT_VALUE <= 3000000`, group by `CONTRACT_VENDOR_NAME`, run a sweep-line across `[CONTRACT_START_DATE, CONTRACT_EXPIRATION_DATE]`, and keep vendors with ≥2 simultaneously active contracts summing `> $3,000,000` (`99` vendors; `55` single-department).
   - Full vendor table in `/out/concurrent_stackers.csv`, exact-$3M overruns in `/out/exact_3m_overruns.csv`, visual in `/out/threshold-bunching.svg`.
5. **Cheapest independent real-world test:** Request the sourcing-event packages and sole-source/cooperative justifications under CA-PRR for the concurrent single-department stacks (`Tevora` `C1909/C2205/C2207/C2212`, `Brightview` `C2884/C2897/C3013`, `J A Momaney` `C2346/C2718/C2857`, `SHI` `C1468/C1515/C2403`) to verify whether scopes were distinct competitive bids or split requirements.
