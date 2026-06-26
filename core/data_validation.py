
def validate_data(df):
    issues = []
    if df['sales'].lt(0).any():
        issues.append("Negative sales detected")
    if df['date'].isna().any():
        issues.append("Invalid date rows")
    return issues
