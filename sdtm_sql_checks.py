import sqlite3
import pandas as pd


def load_sample_sdtm_tables():
    """Load sample CDISC SDTM DM and AE tables for SQLite cross-domain checks."""
    dm = pd.DataFrame({
        'USUBJID': ['SUBJ-101', 'SUBJ-102', 'SUBJ-103', 'SUBJ-104', 'SUBJ-105'],
        'SITEID': ['SITE-01', 'SITE-01', 'SITE-02', 'SITE-02', 'SITE-03'],
        'AGE': [45, 62, 38, 54, 29],
        'SEX': ['M', 'F', 'F', 'M', 'F'],
        'RFICDTC': ['2026-01-10', '2026-01-12', '2026-01-15', '2026-01-18', '2026-01-20']
    })

    ae = pd.DataFrame({
        'USUBJID': ['SUBJ-101', 'SUBJ-102', 'SUBJ-102', 'SUBJ-103', 'SUBJ-104'],
        'AETERM': ['HEADACHE', 'NAUSEA', 'DIZZINESS', 'FATIGUE', 'RASH'],
        'AESEV': ['MILD', 'SEVERE', 'MODERATE', 'MILD', 'SEVERE'],
        'AESER': ['N', 'Y', 'N', 'N', 'Y'],
        'AESTDTC': ['2026-01-14', '2026-01-09', '2026-01-16', '2026-01-19', '2026-01-22'],
        'AEENDTC': ['2026-01-15', '', '2026-01-18', '2026-01-20', None]
    })
    return dm, ae


def run_sql_audit_checks():
    dm, ae = load_sample_sdtm_tables()

    conn = sqlite3.connect(':memory:')
    dm.to_sql('DM', conn, index=False, if_exists='replace')
    ae.to_sql('AE', conn, index=False, if_exists='replace')

    # Query 1: Adverse event starting before informed consent (RFICDTC)
    q1 = """
    SELECT
        dm.SITEID,
        dm.USUBJID,
        dm.RFICDTC AS INFORMED_CONSENT_DATE,
        ae.AETERM,
        ae.AESTDTC AS AE_START_DATE
    FROM DM dm
    INNER JOIN AE ae ON dm.USUBJID = ae.USUBJID
    WHERE ae.AESTDTC IS NOT NULL
      AND TRIM(ae.AESTDTC) != ''
      AND dm.RFICDTC IS NOT NULL
      AND TRIM(dm.RFICDTC) != ''
      AND ae.AESTDTC < dm.RFICDTC;
    """
    print("=== QUERY 1: AE Started Before Informed Consent ===")
    print(pd.read_sql_query(q1, conn).to_string(index=False))

    # Query 2: Site-level subject, AE, and SAE summary (preserving zero-AE sites)
    q2 = """
    SELECT
        dm.SITEID,
        COUNT(DISTINCT dm.USUBJID) AS TOTAL_SUBJECTS,
        COUNT(ae.AETERM) AS TOTAL_AES,
        SUM(CASE WHEN ae.AESER = 'Y' THEN 1 ELSE 0 END) AS SERIOUS_AES
    FROM DM dm
    LEFT JOIN AE ae ON dm.USUBJID = ae.USUBJID
    GROUP BY dm.SITEID
    ORDER BY TOTAL_AES DESC;
    """
    print("\n=== QUERY 2: Site-Level AE & SAE Summary ===")
    print(pd.read_sql_query(q2, conn).to_string(index=False))

    # Query 3: Serious adverse events missing resolution/end dates
    q3 = """
    SELECT
        USUBJID,
        AETERM,
        AESEV,
        AESTDTC,
        AEENDTC
    FROM AE
    WHERE AESER = 'Y'
      AND (AEENDTC IS NULL OR TRIM(AEENDTC) = '');
    """
    print("\n=== QUERY 3: Serious AEs Missing End Dates ===")
    print(pd.read_sql_query(q3, conn).to_string(index=False))

    conn.close()


if __name__ == "__main__":
    run_sql_audit_checks()
