# CDISC SDTM Clinical Data Audit & Automated Edit-Check Pipeline

## Project Overview
An end-to-end Clinical Data Management (CDM) audit conducted on a **306-subject open-source CDISC SDTM clinical trial dataset** covering **Demographics (DM)**, **Adverse Events (AE)**, and **Concomitant Medications (CM)** domains. 

Built using **Python (`pandas`)**, this workflow automates programmatic edit checks to detect temporal anomalies, missing safety endpoints, and cross-domain discrepancies, translating flagged records into a structured, **ICH-GCP compliant Clinical Data Query Log** written in non-leading language.

---

## Key Edit Checks Implemented

| Check ID | Domain(s) | Edit Check Logic | Clinical & Regulatory Rationale |
| :--- | :--- | :--- | :--- |
| **EC-AE-01** | `AE`, `DM` | `AESTDTC < RFSTDTC` (Adverse Event start date prior to first study drug exposure) | Distinguishes pre-existing Medical History (`MH`) from Treatment-Emergent Adverse Events (`TEAE`). |
| **EC-AE-02** | `AE` | `AEENDTC` is null while `AEOUT` is `"RECOVERED/RESOLVED"` | Ensures complete safety resolution timelines prior to Database Lock. |
| **EC-AE-03** | `AE` | `AEENDTC < AESTDTC` | Flags chronological data entry errors where event end precedes onset. |
| **EC-CM-01** | `AE`, `CM` | `AEACN == "DRUG WITHDRAWN"` or `"CONCOMITANT TREATMENT GIVEN"` with no corresponding `CM` record within window | Identifies missing concomitant medication records required to substantiate AE management. |
| **EC-DM-01** | `DM` | Missing `RFSTDTC` or `ARMCD` for randomized/enrolled subjects | Verifies core exposure and treatment arm completeness for primary analysis populations. |

---

## Audit Summary (306 Subjects)
* **Dataset Scope:** 306 subjects across `DM`, `AE`, and `CM` SDTM domains.
* **Discrepancies Flagged:** Pre-dose adverse events (`AESTDTC` preceding `RFSTDTC`), unresolved/missing AE end dates on resolved events, and cross-domain AE–CM reconciliation gaps.
* **Deliverable:** Standardized Clinical Data Query Log (`outputs/clinical_data_query_log.csv`) containing `Query_ID`, `USUBJID`, `Domain`, `Variable`, `Check_ID`, `Flagged_Value`, and `Non_Leading_Query_Text`.

---

## Sample Non-Leading Query Format
> **Check ID:** `EC-AE-01` | **Domain:** `AE` | **Subject:** `01-701-1015`  
> **Query Text:** *"Adverse Event 'HEADACHE' has a reported start date (AESTDTC: 2013-12-28) prior to the subject's first dose of study treatment (RFSTDTC: 2014-01-02). Please review source records and confirm whether the start date is accurate—and if so, record this event on the Medical History (MH) eCRF—or update AESTDTC accordingly."*

---

## Tools & Standards Applied
* **Programming & Analysis:** Python (`pandas`), CSV/Excel validation workflows
* **Clinical Data Standards:** CDISC SDTM (`DM`, `AE`, `CM`), MedDRA & WHODrug coding principles
* **Regulatory & Quality:** ICH E6(R2/R3) Good Clinical Practice (GCP), non-leading query formulation, audit trail readiness

---

## Author & Contact
**Rajan Singh**  
MSc Microbiology | Certified in Good Clinical Practice (NIDA) & Clinical Data Management (The Global Health Network)  
* **LinkedIn:** [linkedin.com/in/rajan-singh-84915637a](https://www.linkedin.com/in/rajan-singh-84915637a)  
* **Email:** bisht.23@outlook.com  
* **Availability:** Open to remote Clinical Data Associate roles, CDM internships, and freelance clinical data cleaning/SDTM audit projects worldwide.


### RBQM Site-Level KRI Tracker (`scripts/rbqm_kri_tracker.py`)
- Monitors site-level Key Risk Indicators—**Data Entry Lag**, **AE Under-Reporting**, and **Query Aging (>14 days)**—aligned with **ICH E6(R3)** risk-based monitoring principles.
- Automatically classifies clinical trial sites into `HIGH RISK`, `MEDIUM RISK`, or `LOW RISK` thresholds and exports `outputs/rbqm_site_kri_report.csv`.
- 

### SQL Cross-Domain SDTM Audit (`scripts/sdtm_sql_checks.py`)
- Uses Python's `sqlite3` and `pandas` to run relational edit checks across `DM` and `AE` tables (`INNER JOIN` temporal checks, `LEFT JOIN` + `GROUP BY` site safety rollups, and `NULL`/blank checks on open SAEs).
- 
