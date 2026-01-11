import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from mlxtend.frequent_patterns import apriori, association_rules

DATA_TX = "data/transactions.csv"  # line-items (invoice-level flattened)
DATA_INV = "data/invoices.csv"
DATA_PROD = "data/products.csv"

def load_transactions():
    try:
        df = pd.read_csv(DATA_TX, dtype={'product_id':int})
        # ensure date col as string
        if 'date' in df.columns:
            df['date'] = df['date'].astype(str)
        return df
    except Exception as e:
        return pd.DataFrame()

def load_invoices():
    try:
        return pd.read_csv(DATA_INV)
    except:
        return pd.DataFrame()

def load_products():
    try:
        return pd.read_csv(DATA_PROD)
    except:
        return pd.DataFrame()

# ----- simple daily totals forecast using linear regression -----
def daily_totals_forecast(df, days_ahead=1):
    if df.empty: return None
    daily = df.groupby('date')['line_total'].sum().reset_index().sort_values('date')
    daily = daily.reset_index(drop=True)
    if len(daily) < 3: return None
    X = np.arange(len(daily)).reshape(-1,1)
    y = daily['line_total'].values
    m = LinearRegression().fit(X, y)
    pred = m.predict(np.array([[len(daily) + (days_ahead-1)]]))[0]
    return float(max(pred, 0))

# ----- product demand forecast (per product) using RF on lag features -----
def product_demand_forecast(df, product_id, n_lags=7):
    dfp = df[df['product_id']==product_id].copy()
    if dfp.empty: return None
    daily = dfp.groupby('date')['qty'].sum().reset_index().sort_values('date')
    daily['date'] = pd.to_datetime(daily['date'])
    daily = daily.set_index('date').resample('D').sum().fillna(0).reset_index()
    for lag in range(1, n_lags+1):
        daily[f'lag_{lag}'] = daily['qty'].shift(lag)
    daily = daily.dropna()
    if len(daily) < 10: return None
    features = [f'lag_{i}' for i in range(1, n_lags+1)]
    X = daily[features].values
    y = daily['qty'].values
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)
    last = daily[features].iloc[-1].values.reshape(1,-1)
    pred = model.predict(last)[0]
    return float(max(pred, 0))

# ----- inventory reorder hints (simple) -----
def reorder_suggestions(df_transactions, products_df, days_threshold=15):
    if df_transactions.empty or products_df.empty:
        return pd.DataFrame()
    days = (pd.to_datetime(df_transactions['date']).max() - pd.to_datetime(df_transactions['date']).min()).days + 1
    sold = df_transactions.groupby('product_id')['qty'].sum().reset_index()
    sold['avg_daily'] = sold['qty'] / max(days,1)
    merged = products_df.merge(sold, left_on='product_id', right_on='product_id', how='left').fillna(0)
    merged['days_left'] = merged['stock'] / (merged['avg_daily'] + 1e-9)
    merged['reorder'] = merged['days_left'] < days_threshold
    return merged.sort_values('days_left')

# ----- apriori market basket -----
def apriori_rules(df_lineitems, min_support=0.01, min_threshold=0.3):
    # df_lineitems must have invoice_id, product_name
    if df_lineitems.empty: return None, None
    basket = df_lineitems.groupby(['invoice_id','product_name']).size().unstack(fill_value=0)
    basket = basket.applymap(lambda x: 1 if x>0 else 0)
    try:
        frequent = apriori(basket, min_support=min_support, use_colnames=True)
        rules = association_rules(frequent, metric="confidence", min_threshold=min_threshold)
        return frequent.sort_values('support', ascending=False), rules.sort_values('confidence', ascending=False)
    except Exception as e:
        return None, None

# ----- customer segmentation (RFM + KMeans) -----
def customer_segmentation(df_lineitems):
    if df_lineitems.empty: return pd.DataFrame(), None
    df = df_lineitems.copy()
    df['date'] = pd.to_datetime(df['date'])
    snapshot = df['date'].max() + pd.Timedelta(days=1)
    agg = df.groupby('customer_id').agg({
        'date': lambda x: (snapshot - x.max()).days,
        'invoice_id': 'nunique',
        'line_total': 'sum'
    }).reset_index()
    agg.columns = ['customer_id','recency','frequency','monetary']
    X = agg[['recency','frequency','monetary']].fillna(0).values
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)
    kmeans = KMeans(n_clusters=4, random_state=42).fit(Xs)
    agg['cluster'] = kmeans.labels_
    return agg, kmeans
