"""Descriptive and exploratory statistics, with explicit denominators."""
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from statsmodels.stats.proportion import proportion_confint, confint_proportions_2indep
from statsmodels.stats.multitest import multipletests

def kpi(df):
    n, k = len(df), int(df.Revenue.sum())
    low, high = proportion_confint(k,n,method='wilson') if n else (np.nan,np.nan)
    return dict(sessions=n,purchases=k,conversion=k/n if n else np.nan,ci_low=float(low),ci_high=float(high))
def segments(df, column):
    records=[]
    for value, group in df.groupby(column, observed=True):
        records.append({column:str(value),**kpi(group)})
    return pd.DataFrame(records)
def association_tests(df):
    rows=[]
    for col in ['VisitorType','Weekend','Month']:
        table=pd.crosstab(df[col],df.Revenue)
        stat,p,dof,expected=chi2_contingency(table,correction=False)
        rows.append(dict(variable=col,chi2=float(stat),p=float(p),dof=int(dof),
             cramers_v=float(np.sqrt(stat/(len(df)*min(table.shape[0]-1,table.shape[1]-1)))),
             min_expected=float(expected.min()),cells_expected_lt5=int((expected<5).sum())))
    adjusted=multipletests([r['p'] for r in rows],method='holm')[1]
    for row,p in zip(rows,adjusted): row['p_holm']=float(p)
    return pd.DataFrame(rows)
def visitor_difference(df):
    a=df[df.VisitorType=='New_Visitor'].Revenue
    b=df[df.VisitorType=='Returning_Visitor'].Revenue
    low,high=confint_proportions_2indep(int(a.sum()),len(a),int(b.sum()),len(b),method='newcomb')
    return dict(comparison='New minus Returning',difference=float(a.mean()-b.mean()),ci_low=float(low),ci_high=float(high),method='Newcombe 95%, unadjusted exploratory comparison')
