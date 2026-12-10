# San Diego cross-registry audit: FPPC Form 460 campaign contributions (2018–2021) preceding city contract awards and ECCO corporate-ban control

Cross-matching all 29,997 City of San Diego FPPC Form 460 campaign filings from 2018–2021 ($29.60 million in Schedule A/C contributions) against 861 unique normalized Ariba goods-and-services contractors yields a sharp split between direct corporate giving and PAC/employee channels. Consistent with San Diego's Election Campaign Control Ordinance (SDMC §27.2950), **zero direct organizational contributions (`$0`, 0 transactions) flowed from any city contractor to a San Diego municipal candidate committee** (a verified legal null control). Instead, **$37,500.00 across 8 direct corporate/organizational contributions** went to ballot-measure committees, Chamber PACs, and a 2020 State Assembly committee — led by **Republic Services Inc** ($29,000 direct + $6,548.91 employee gifts across $25.03M in city contracts) and **EDCO Disposal Corporation** ($5,000 direct + $2,200 employee gifts across a $21.0M contract) — while **$138,812.04** across **54 matched contractors** (45 commercial, 9 public/nonprofit) reflects combined direct and aggregated employee giving, **84.5% ($117,234.96) preceding a contract start date**. Critically, San Diego's open-data campaign archive cuts off in 2021, leaving the entire **2022–2026** election period dark without a NetFile/CPRA pull.

---

## 1. What was found?

*Zero-PII attestation: No individual person's name or street address appears in any output file or table below. Distinct individual employee donors are counted solely via deterministic blind HMAC tokens (`person_*`), and candidate committees are identified strictly by their public FPPC Committee ID and office/cycle class.*

### A. Verified null control & all 8 direct organizational contributions ($37,500.00)

Across 27,313 positive Schedule A/C contributions ($29,596,117.43) filed in 2018–2021:

- **Direct organizational gifts (`OTH`/`COM`/`SCC`/`PTY`) to San Diego municipal candidates (Mayor, City Council, City Attorney):** **`0` transactions / `$0.00`** (verified null control confirming SDMC §27.2950 compliance in direct Form 460 filings).
- **Direct organizational gifts by Ariba contractors to PACs, ballot measures, and non-city committees:** **`8` transactions totaling `$37,500.00`** — all 8 preceded subsequent city contract start dates for the contributing vendor (`2` within 365 days):

| Date | Corporate / Institutional Entity | Code | Amount | Recipient Committee (Zero-PII Label) | Channel | Vendor Contract IDs (Authorized) | Precedes Start (≤365d) |
| :--- | :--- | :--- | ---: | :--- | :--- | :--- | :--- |
| 2018-09-14 | Republic Services Inc | `OTH` | $10,000.00 | FPPC #1399478 · Yes! For a Better San Diego | Ballot/PAC | `C1142`, `C2337`, `C2631` ($25.03M) | Yes (No) |
| 2020-03-19 | Republic Services Inc | `OTH` | $10,000.00 | FPPC #1335312 · San Diego Regional Chamber of Commerce PAC | Ballot/PAC | `C1142`, `C2337`, `C2631` ($25.03M) | Yes (No) |
| 2018-07-19 | EDCO Disposal Corporation | `OTH` | $5,000.00 | FPPC #1399478 · Yes! For a Better San Diego | Ballot/PAC | `C666` ($21.00M) | Yes (No) |
| 2019-04-11 | Republic Services Inc | `OTH` | $4,000.00 | FPPC #1415056 (State Assembly Candidate, 2020) | State Cand. | `C1142`, `C2337`, `C2631` ($25.03M) | Yes (**Yes**) |
| 2018-10-06 | Republic Services Inc | `OTH` | $2,500.00 | FPPC #1335312 · San Diego Regional Chamber of Commerce PAC | Ballot/PAC | `C1142`, `C2337`, `C2631` ($25.03M) | Yes (No) |
| 2020-06-30 | Republic Services Inc | `OTH` | $2,500.00 | FPPC #1415056 (State Assembly Candidate, 2020) | State Cand. | `C1142`, `C2337`, `C2631` ($25.03M) | Yes (No) |
| 2020-09-10 | Jewish Family Service of San Diego | `OTH` | $2,500.00 | FPPC #1430859 · Yes on Measure A - Homes for San Diegans | Ballot/PAC | `C752`, `C1983`, `C2659`, `C2780` ($26.53M) | Yes (No) |
| 2020-09-09 | T-Mobile USA Inc | `OTH` | $1,000.00 | FPPC #1415056 (State Assembly Candidate, 2020) | State Cand. | `C1493` ($7.66M) | Yes (**Yes**) |

### B. Top commercial contractors by combined direct + aggregated employee giving (45 commercial, $97,271.59)

Separating **45 commercial contractors ($97,271.59)** from **9 public/educational/nonprofit employers ($41,540.45**, led by University of San Diego $18,775 and San Diego Unified School District $7,330.05):

| Commercial Contractor | Total Linked Giving | Direct Org | Employee Agg. (Blind `person_*` Count) | Pre-Award Total (≤365d) | Contracts (Authorized) | Top Recipient Committee |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| Republic Services Inc | $35,548.91 | $29,000.00 | $6,548.91 (10 donors) | $35,548.91 ($7,185.91) | 3 ($25.03M) | FPPC #1335312 · Chamber PAC |
| Liquid Environmental Solutions | $11,700.00 | $0.00 | $11,700.00 (4 donors) | $11,700.00 ($0.00) | 1 ($0.30M) | FPPC #1417787 · Success San Diego (IE) |
| Wood Smith Henning & Berman LLP | $7,358.23 | $0.00 | $7,358.23 (5 donors) | $100.00 ($100.00) | 1 ($0.85M) | FPPC #1414821 (Mayoral Cand., 2020) |
| EDCO Disposal Corporation | $7,200.00 | $5,000.00 | $2,200.00 (2 donors) | $6,050.00 ($1,050.00) | 1 ($21.00M) | FPPC #1399478 · Yes! For a Better SD |
| LeSar Development Consultants | $5,300.00 | $0.00 | $5,300.00 (3 donors) | $0.00 ($0.00) | 1 ($0.08M) | FPPC #1414821 (Mayoral Cand., 2020) |
| Bank of America NA | $3,100.00 | $0.00 | $3,100.00 (6 donors) | $2,650.00 ($2,650.00) | 1 ($18.20M) | FPPC #1414821 (Mayoral Cand., 2020) |
| Vulcan Materials Company | $3,100.00 | $0.00 | $3,100.00 (4 donors) | $3,100.00 ($0.00) | 5 ($124.78M) | FPPC #1414821 (Mayoral Cand., 2020) |
| Tootris LLC | $2,550.00 | $0.00 | $2,550.00 (1 donor) | $2,550.00 ($0.00) | 1 ($1.37M) | FPPC #1414821 (Mayoral Cand., 2020) |

---

## 2. What might it suggest?

- **Regulatory channel substitution:** Because San Diego Municipal Code **§27.2950** prohibits direct non-individual (corporate/organizational) contributions to municipal candidates, corporate contractors cannot donate directly to Mayor or Council campaigns — and indeed `$0` did. Where municipal contractors (`Republic Services Inc`, `EDCO Disposal Corporation`, `T-Mobile USA Inc`) spent corporate treasury money, it flowed instead into **ballot-measure / Chamber PACs** ($30,000) and a **State Assembly committee** ($7,500) governed by California Political Reform Act rules, alongside aggregated individual employee contributions.
- **Data-currency blind spot:** Because `data.sandiego.gov` has not published `financial_support_2022–2026` CSVs, recent 2022–2026 contract awards cannot be cross-checked against concurrent campaign cycles via the open-data portal.

---

## 3. What could innocently explain it? (Plus nulls & methodological limits)

- **Large-employer baseline & personal political speech:** Individual employees of large institutions (`University of San Diego`, `Bank of America NA`, `Microsoft`, `Motorola Solutions`, `Vulcan Materials`) lawfully make personal campaign donations independent of their employer's procurement bids.
- **Modest portfolio-size difference (calibrated null/weak effect):** Matched contractors hold a median contract portfolio of **$1,677,434.38** versus **$1,501,324.45** for unmatched contractors (**1.12× ratio**) — no dramatic median portfolio jump across the full population of 861 vendors.
- **Temporal artifact of 2018–2021 filing window vs active 2017–2026 contracts:** Because most currently active Ariba contracts started between 2021 and 2026, any 2018–2020 donation mechanically precedes later contract start dates; only **$18,718.91** (13.5% of matched dollars) occurred strictly within **365 days** prior to a contract start date.
- **Name-matching misses (false negatives):** Exact normalized legal-name matching misses subsidiaries, DBAs, parent holding companies, and officers who list a different employer or LLC; resolving those requires California Secretary of State corporate-officer registry linkage.

---

## 4. How can a resident reproduce it?

1. **Pinned source URLs & SHA-256 digests:**
   - `goods_and_services_contract_spend_datasd.csv`: `c673a52b0f1004190e87d1a909d322343a6b0bdc9db16b1ed194b6222ab42462`
   - `financial_support_2018_datasd.csv`: `427db0995e200e1c0756a32c1689a06cff781a211f409b4050e977348d212621`
   - `financial_support_2019_datasd.csv`: `26094d8d815f142a33e6a74cbb2566bcce8d4686ab6c81be4cae72a3aeec6a1e`
   - `financial_support_2020_datasd.csv`: `dfdc796dc4850a3ee861e7afcfb95c9a0c302ad98b1c4787d16e07e12d48a113`
   - `financial_support_2021_datasd.csv`: `08431d0a60377ffe440adde990a3e9a4527dc37d18e7f89a8f4e9bbcf404ce24`
2. **Offline replay:** Run `westmarch check work/01/n_01m9h2ya9k3gyyz2jetfrryqq9` (executes `python3 -I /work/run.py` inside `--network=none` Docker image `python@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64`).
3. **Cheapest independent real-world test:** Pull 2022–2026 Form 460 filings from the City of San Diego City Clerk NetFile/eFile portal (or file a CA-PRR request for updated `financial_support_2022–2026` CSV exports) and re-run this exact offline join script to close the 2022–2026 coverage gap.
