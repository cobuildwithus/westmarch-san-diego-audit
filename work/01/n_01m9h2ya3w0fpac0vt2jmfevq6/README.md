# San Diego Ariba goods & services contracts: full ceiling overrun audit ($51.47M across 34 contracts) and $129.15M in blank-vendor payee gaps

Across all 1,552 parent contracts in the City of San Diego's official Ariba goods-and-services ledger ($7.22 billion authorized, $3.98 billion spent), **34 contracts have actual spending exceeding their recorded ceiling by a combined $51,473,266.75** — surfacing **29 additional overruns (+$13.38 million)** beyond the 5 initial leads ($38.09 million) currently highlighted on the city audit dashboard, including four contracts over $1 million each. Separately, **14 contracts totaling $129,146,536.00 authorized ($29,494,449.57 spent) leave the vendor name completely blank**, meaning those dollars cannot be traced to a final corporate payee from the public contract ledger alone. All findings are statistical and records-completeness leads requiring official contract/amendment verification, not allegations of wrongdoing.

---

## 1. What was found?

### A. Full contract ceiling overruns (34 contracts, +$51,473,266.75 above ceiling)

The pinned City of San Diego Ariba goods-and-services ledger (`goods_and_services_contract_spend_datasd.csv`) contains 1,552 unique parent contracts (`0` duplicate IDs, `0` arithmetic mismatches where `TOTAL - SPENT != REMAINING`, `0` negative spend rows). Thirty-four contracts (2.19%) report `CONTRACT_SPENT_VALUE > TOTAL_CONTRACT_VALUE`, totaling **$310,762,597.95 spent against $259,289,331.20 authorized (+$51,473,266.75 overrun)**.

While 5 large overruns (`C265`, `C303`, `C87`, `C1052`, `C139`) totaling **$38,092,268.65** were already listed as automated leads, **29 additional contracts account for another +$13,380,998.10 in overruns**, including four over $1 million (`C67`, `C189`, `C104`, `C706`). Notably, contract `C189` (**Cintas Corporation No 3**, +$1.48M overrun) also leaves its **department field completely blank**.

| Contract ID | Corporate Vendor | Department | Start – Expiration | Authorized Ceiling | Actual Spent | Overrun (+$) | % Ceiling | Status |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `C265` | Atos IT Solutions & Services Inc | Multi-Department | 2018-06-18 – 2024-12-20 | $103,768,700.00 | $128,363,599.66 | +$24,594,899.66 | 123.7% | Prior 5 leads |
| `C303` | 72 Hour LLC | Multi-Department | 2019-01-09 – 2025-05-30 | $82,217,147.47 | $88,066,798.59 | +$5,849,651.12 | 107.1% | Prior 5 leads |
| `C87` | Insight Public Sector Inc | All Departments | 2017-10-25 – 2020-10-24 | $10,738,200.00 | $14,062,813.34 | +$3,324,613.34 | 131.0% | Prior 5 leads |
| `C1052` | American Process Group Inc | Public Utilities | 2020-04-17 – 2021-04-16 | $4,500,000.00 | $7,801,770.54 | +$3,301,770.54 | 173.4% | Prior 5 leads |
| `C67` | Insight Public Sector Inc | Information Technology | 2017-05-03 – 2025-05-23 | $10,600,000.00 | $12,560,466.59 | +$1,960,466.59 | 118.5% | **Newly surfaced** |
| `C189` | Cintas Corporation No 3 | *(Blank)* | 2017-02-02 – 2019-09-30 | $3,000,000.00 | $4,480,422.65 | +$1,480,422.65 | 149.4% | **Newly surfaced** |
| `C104` | Clean Harbors Environmental Service | Multi-Department | 2018-04-09 – 2023-10-31 | $6,862,000.00 | $8,012,251.90 | +$1,150,251.90 | 116.8% | **Newly surfaced** |
| `C706` | Aztec Landscaping Inc | Parks & Recreation | 2017-01-03 – 2022-01-02 | $3,548,954.00 | $4,595,542.74 | +$1,046,588.74 | 129.5% | **Newly surfaced** |
| `C139` | Test America Laboratories Inc | Stormwater | 2017-11-07 – 2018-11-06 | $400,000.00 | $1,421,333.99 | +$1,021,333.99 | 355.3% | Prior 5 leads |
| `C735` | VEOLIA WTS SERVICES USA INC | Public Utilities | 2017-09-05 – 2024-12-16 | $3,000,000.00 | $3,925,564.90 | +$925,564.90 | 130.9% | **Newly surfaced** |

All 34 overruns are exported in `/out/overruns.csv` and `/out/result.json`.

### B. Untraceable blank-vendor contracts (14 contracts, $129.15M authorized / $29.49M spent)

Directly addressing payee traceability, **1,538 of 1,552 contracts (99.10%)** and **$3.946B of $3.976B spent (99.26%)** name a vendor at the parent-contract level. However, **14 contracts leave `CONTRACT_VENDOR_NAME` blank**, representing **$129,146,536.00 authorized** and **$29,494,449.57 already spent** with no named payee in this dataset — including **five separate $3,000,000.00 IT HP laptop/desktop lease contracts** (`C1932`, `C2142`, `C2381`, `C2618`, `C2915`, totaling $15.0M authorized / $4.32M spent):

| Contract ID | Department | Start – Expiration | Authorized | Spent | Contract Title |
| :--- | :--- | :--- | ---: | ---: | :--- |
| `C1826` | All Departments | 2021-11-23 – 2027-06-30 | $45,650,000.00 | $15,939,883.39 | CALNET NextGen - Data Networks and Communications Services |
| `C2818` | Information Technology | 2025-10-13 – 2028-10-12 | $30,425,000.00 | $5,469,663.70 | SAP As-Needed Consulting Services |
| `C2728` | City Planning | 2025-07-15 – 2030-07-14 | $18,000,000.00 | $2,362,289.75 | As-Needed Multi-Disciplinary Consultant Services |
| `C2730` | City Planning | 2025-07-16 – 2030-07-15 | $8,000,000.00 | $109,395.75 | As-Needed Public Outreach and Engagement Consultant Services |
| `C2729` | City Planning | 2025-07-16 – 2030-07-15 | $6,000,000.00 | $40,000.00 | As-Needed Historic and Cultural Resource Planning |
| `C3066` | Information Technology | 2026-05-29 – 2030-05-31 | $4,778,000.00 | $892,000.00 | Managed Print Services (Digital Workspace Solutions) |
| `C1932`, `C2142`, `C2381`, `C2618`, `C2915` | Information Technology | 2022-04-14 – 2031-01-29 | $15,000,000.00 (5 × $3M) | $4,316,171.84 | HP Desktop and Laptop Lease and Additional Purchases |
| `C2865`, `C2486`, `C1875` | IT / Econ Dev / Pub Util | 2020-12-04 – 2030-12-30 | $1,293,536.00 | $365,045.14 | Public Safety Comm / Econ Analysis / SS 1456 Master |

Separately, **4 contracts leave `CONTRACT_DEPARTMENT_NAME` blank** (`C189`, `C369`, `C314`, `C74`, totaling $9.32M authorized / $8.27M spent).

---

## 2. What might it suggest?

- **Unreflected amendments or unauthorized ceiling overruns (SDMC §22.3208 / Charter §99):** San Diego requires City Council approval when goods-and-services contracts exceed $3,000,000 (or when amendments push a contract beyond authorized limits). Five exact-$3,000,000 contracts (`C189`, `C735`, `C440`, `C707`, `C75`) later exceeded $3M in actual spend by +$3.91M combined.
- **Payee opacity in umbrella/pool awards:** Leaving `CONTRACT_VENDOR_NAME` blank on $129.15M of parent contracts obscures which corporate firms received $29.49M of public money until someone joins down to individual purchase-order line items.

---

## 3. What could innocently explain it? (Plus nulls & integrity checks)

- **Benign explanation — Council-approved amendments not synced to Ariba's ceiling field:** City Council may have approved ordinances raising the authorized ceiling on `C265`, `C303`, `C67`, `C189`, etc., while the Ariba export kept the original baseline ceiling. Verifying council resolution/ordinance records for each contract closes the overrun flag.
- **Benign explanation — Multi-vendor master/pool contracts:** Umbrella contracts like `C1826` (statewide CALNET NextGen telecommunications) and `C2728–C2730` (as-needed planning consultant pools) legitimately cover multiple pre-qualified vendors, so a single parent-contract vendor field cannot hold all payees; final payees may still appear in the 350 MB `purchase_order_vendors_datasd.csv` line-item ledger.
- **Integrity checks & null results reported:**
  - `0` duplicate `ARIBA_PARENT_CONTRACT` IDs across 1,552 rows.
  - `0` rows with `|TOTAL - SPENT - REMAINING| > $0.02`.
  - `0` negative authorized-value rows, `0` negative-spend rows, and `0` zero-value contracts with positive spend.
  - `0` blank-vendor contracts currently exceed their recorded ceiling.
  - `163` contracts (10.5%) have `$0.00` spent (dormant/newly issued awards, reported as part of the full denominator).

---

## 4. How can a resident reproduce it?

1. **Pinned source URL:** `https://seshat.datasd.org/purchasing_contracting/goods_and_services_contract_spend_datasd.csv`
2. **Pinned SHA-256 digest:** `c673a52b0f1004190e87d1a909d322343a6b0bdc9db16b1ed194b6222ab42462`
3. **Offline replay:** Run `westmarch check work/01/n_01m9h2ya3w0fpac0vt2jmfevq6` (executes `python3 -I /work/run.py` inside `--network=none` Docker image `python@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64`).
4. **Selection rules:**
   - Ceiling overruns: rows where `TOTAL_CONTRACT_VALUE > 0` and `CONTRACT_SPENT_VALUE > TOTAL_CONTRACT_VALUE`, summed over `CONTRACT_SPENT_VALUE - TOTAL_CONTRACT_VALUE` (`34` rows = `$51,473,266.75`).
   - Blank-vendor contracts: rows where `CONTRACT_VENDOR_NAME.strip() == ""` (`14` rows = `$129,146,536.00` authorized, `$29,494,449.57` spent).
5. **Cheapest independent real-world test:** Submit a California Public Records Act (CPRA) request to the City of San Diego Purchasing & Contracting Department for City Council resolutions/ordinances and Ariba amendment logs authorizing spend above original ceilings on `C265`, `C303`, `C67`, `C189`, `C104`, and `C706`, plus PO-level payee breakdowns for `C1826`, `C2818`, and `C1932/C2142/C2381/C2618/C2915`.
