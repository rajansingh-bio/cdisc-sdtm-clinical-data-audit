import pandas as pd

def run_sdtm_edit_checks(dm_path: str, ae_path: str, cm_path: str) -> pd.DataFrame:
    """
    Automated CDISC SDTM edit checks across DM, AE, and CM domains.
    Generates an ICH-GCP compliant non-leading Clinical Data Query Log.
    """
    dm = pd.read_csv(dm_path)
    ae = pd.read_csv(ae_path)
    cm = pd.read_csv(cm_path)

    queries = []

    # EC-DM-01: Missing first exposure date (RFSTDTC) for assigned subjects
    missing_rfstdtc = dm[dm["ARMCD"].notna() & dm["RFSTDTC"].isna()]
    for _, row in missing_rfstdtc.iterrows():
        queries.append({
            "USUBJID": row["USUBJID"],
            "Domain": "DM",
            "Variable": "RFSTDTC",
            "Check_ID": "EC-DM-01",
            "Flagged_Value": f"ARMCD: {row['ARMCD']} | RFSTDTC: NULL",
            "Non_Leading_Query_Text": (
                f"Subject is assigned to treatment arm {row['ARMCD']}, but the date of first study "
                "treatment exposure (RFSTDTC) is missing. Please verify dosing records and provide "
                "RFSTDTC or confirm if the subject was never dosed."
            ),
        })

    # Merge RFSTDTC into AE for pre-dose comparison
    ae_dm = ae.merge(dm[["USUBJID", "RFSTDTC"]], on="USUBJID", how="left")

    # EC-AE-01: Adverse Event start date prior to first study drug dose
    pre_dose_ae = ae_dm[
        ae_dm["AESTDTC"].notna()
        & ae_dm["RFSTDTC"].notna()
        & (ae_dm["AESTDTC"] < ae_dm["RFSTDTC"])
    ]
    for _, row in pre_dose_ae.iterrows():
        queries.append({
            "USUBJID": row["USUBJID"],
            "Domain": "AE",
            "Variable": "AESTDTC",
            "Check_ID": "EC-AE-01",
            "Flagged_Value": f"AESTDTC: {row['AESTDTC']} | RFSTDTC: {row['RFSTDTC']}",
            "Non_Leading_Query_Text": (
                f"Adverse Event '{row['AETERM']}' has a reported start date ({row['AESTDTC']}) "
                f"prior to first study drug administration ({row['RFSTDTC']}). Please review source "
                "records and confirm whether the onset date is accurate—and if so record on the "
                "Medical History (MH) eCRF—or update AESTDTC accordingly."
            ),
        })

    # EC-AE-02: Event marked RECOVERED/RESOLVED with missing AEENDTC
    missing_aeendtc = ae[
        (ae["AEOUT"] == "RECOVERED/RESOLVED") & ae["AEENDTC"].isna()
    ]
    for _, row in missing_aeendtc.iterrows():
        queries.append({
            "USUBJID": row["USUBJID"],
            "Domain": "AE",
            "Variable": "AEENDTC",
            "Check_ID": "EC-AE-02",
            "Flagged_Value": "AEOUT: RECOVERED/RESOLVED | AEENDTC: NULL",
            "Non_Leading_Query_Text": (
                f"Adverse Event '{row['AETERM']}' is marked as RECOVERED/RESOLVED but the end date "
                "(AEENDTC) is blank. Please review source documentation and enter the resolution "
                "date or update the event outcome."
            ),
        })

    # EC-AE-03: AE end date earlier than start date
    invalid_ae_dates = ae[
        ae["AESTDTC"].notna()
        & ae["AEENDTC"].notna()
        & (ae["AEENDTC"] < ae["AESTDTC"])
    ]
    for _, row in invalid_ae_dates.iterrows():
        queries.append({
            "USUBJID": row["USUBJID"],
            "Domain": "AE",
            "Variable": "AEENDTC",
            "Check_ID": "EC-AE-03",
            "Flagged_Value": f"AESTDTC: {row['AESTDTC']} | AEENDTC: {row['AEENDTC']}",
            "Non_Leading_Query_Text": (
                f"Adverse Event '{row['AETERM']}' has an end date ({row['AEENDTC']}) earlier than "
                f"the reported start date ({row['AESTDTC']}). Please verify source records and "
                "clarify the correct onset and resolution dates."
            ),
        })

    # EC-CM-01: AE action indicates concomitant treatment with no CM record for subject
    cm_subjects = set(cm["USUBJID"].dropna().unique())
    ae_conmed = ae[
        (ae["AEACN"] == "CONCOMITANT TREATMENT GIVEN")
        & (~ae["USUBJID"].isin(cm_subjects))
    ]
    for _, row in ae_conmed.iterrows():
        queries.append({
            "USUBJID": row["USUBJID"],
            "Domain": "CM",
            "Variable": "CMTRT",
            "Check_ID": "EC-CM-01",
            "Flagged_Value": "AEACN: CONCOMITANT TREATMENT GIVEN | CM: None",
            "Non_Leading_Query_Text": (
                f"Adverse Event '{row['AETERM']}' ({row['AESTDTC']}) indicates concomitant treatment "
                "was administered, but no corresponding medication record appears on the Concomitant "
                "Medications (CM) eCRF. Please review source records and add the medication entry "
                "or clarify AE action taken."
            ),
        })

    query_log = pd.DataFrame(queries)
    if not query_log.empty:
        query_log.insert(0, "Query_ID", [f"QRY-{i:03d}" for i in range(1, len(query_log) + 1)])
        query_log["Query_Status"] = "Open"
    return query_log


if __name__ == "__main__":
    log_df = run_sdtm_edit_checks("data/dm.csv", "data/ae.csv", "data/cm.csv")
    log_df.to_csv("outputs/clinical_data_query_log.csv", index=False)
    print(f"Generated {len(log_df)} clinical data queries.")
