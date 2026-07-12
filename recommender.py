
import pandas as pd

def fund_recommender(sharpe_risk_df, risk_appetite):
    """
    Simple Fund Recommender

    Parameters:
    sharpe_risk_df (DataFrame): must contain columns 'scheme_name', 'risk_category', 'sharpe_ratio'
    risk_appetite (str): 'Low', 'Moderate', 'High', or 'Very High'

    Returns:
    DataFrame: top 3 funds by Sharpe ratio within matching risk category
    """
    matched = sharpe_risk_df[sharpe_risk_df['risk_category'] == risk_appetite]
    top3 = matched.sort_values('sharpe_ratio', ascending=False).head(3)

    print(f"\nTop 3 Recommended Funds for '{risk_appetite}' Risk Appetite:")
    print(top3[['scheme_name', 'risk_category', 'sharpe_ratio']].to_string(index=False))
    return top3


if __name__ == "__main__":
    # Example usage — requires a CSV with amfi_code, scheme_name, risk_category, sharpe_ratio
    df = pd.read_csv("../outputs/fund_scorecard.csv")
    fund_recommender(df, "Moderate")
