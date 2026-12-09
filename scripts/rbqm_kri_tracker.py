import pandas as pd

# 1. Site-Level Clinical Data
data = {
    'SITEID': ['SITE-101', 'SITE-102', 'SITE-103', 'SITE-104', 'SITE-105'],
    'TOTAL_SUBJECTS': [45, 30, 50, 25, 40],
    'TOTAL_AES': [92, 12, 105, 55, 84],
    'AVG_ENTRY_LAG_DAYS': [3.2, 4.1, 8.5, 2.8, 6.2],
    'OPEN_QUERIES': [18, 10, 42, 8, 25],
    'QUERIES_OVER_14_DAYS': [2, 1, 19, 0, 8]
}

df = pd.DataFrame(data)

# 2. Calculate Key Risk Indicators (KRIs)
df['AE_PER_SUBJECT'] = (df['TOTAL_AES'] / df['TOTAL_SUBJECTS']).round(2)
df['AGED_QUERY_PCT'] = ((df['QUERIES_OVER_14_DAYS'] / df['OPEN_QUERIES']) * 100).round(1)

# 3. Assign RBQM Risk Levels
def assign_risk(row):
    flags = []
    if row['AE_PER_SUBJECT'] < 1.0:
        flags.append('Low AE Reporting')
    if row['AVG_ENTRY_LAG_DAYS'] > 5.0:
        flags.append('High Entry Lag')
    if row['AGED_QUERY_PCT'] > 25.0:
        flags.append('Query Aging')

    if len(flags) >= 2:
        return 'HIGH RISK', ', '.join(flags)
    elif len(flags) == 1:
        return 'MEDIUM RISK', ', '.join(flags)
    else:
        return 'LOW RISK', 'Within Thresholds'

df[['RISK_LEVEL', 'RISK_TRIGGERS']] = df.apply(
    lambda row: pd.Series(assign_risk(row)), axis=1
)

# 4. Display & Export Report
report = df[['SITEID', 'AE_PER_SUBJECT', 'AVG_ENTRY_LAG_DAYS', 'AGED_QUERY_PCT', 'RISK_LEVEL', 'RISK_TRIGGERS']]
print(report.to_string(index=False))

report.to_csv('rbqm_site_kri_report.csv', index=False)
print("\nSaved successfully to rbqm_site_kri_report.csv")
