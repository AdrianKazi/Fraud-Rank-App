import pandas as pd
import numpy as np
from sklearn import preprocessing
from datetime import datetime
np.float_ = np.float64
from prophet import Prophet
# from fbprophet import Prophet
from datetime import datetime
import plotly.express as px
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import IsolationForest

################### DATA TRANSFORMATION

def encode_month_id(trans_df):
    # Label encodes month_id based on all dates available within the transaction dataset
    global month_id_encoder
    trans_df['date'] = pd.to_datetime(trans_df['date'])
    trans_df['date_first_month'] = trans_df['date'].apply(lambda x: datetime(year = x.year, month = x.month, day = 1)) # 1 dzień miesiąca
    month_id_encoder = preprocessing.LabelEncoder() # label encoder
    trans_df['month_id'] = month_id_encoder.fit_transform(trans_df['date_first_month'])
    trans_df.drop('date_first_month', axis=1, inplace=True)
    return trans_df

def decode_month_id(trans_df):
    # Label decodes month_id based on all dates available within the transaction dataset
    trans_df['date'] = pd.to_datetime(trans_df['date'])
    trans_df['date_first_month'] = trans_df['date'].apply(lambda x: datetime(year = x.year, month = x.month, day = 1)) # 1 dzień miesiąca
    trans_df['month_id'] = month_id_encoder.transform(trans_df['date_first_month'])
    trans_df.drop('date_first_month', axis=1, inplace=True)
    return trans_df
