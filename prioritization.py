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
import streamlit as st

from data_transformations import encode_month_id, decode_month_id

"""
When table is about to be tested for anomaly detection we want to check an anomaly,
e.g. of atm_sum across all month_ids of given account_id not only for those month_ids
where sum_atm was detected. This function returns table with all month_ids of account_id
with sum_atm = 0 on every month where account_id made any transaction excluding card withdrawal
and sum_atm same as he/she had in every month_id that there were at least 1 card withdrawal transaction
"""

################### ANOMALIES

def heuristic_hit_across_all_months(trans_df, hit_df, variable):
  merged = pd.merge(hit_df,
                    trans_df[['account_id','month_id']].drop_duplicates().reset_index(drop = True),
                    how = 'right',
                    on = ['account_id','month_id'])
  merged['date'] = pd.to_datetime(merged['date'], errors='coerce')
  merged['date'] = merged['date'].fillna(pd.to_datetime(0, format='%Y-%m-%d', errors='coerce'))
  merged = merged.fillna(0)
  merged = pd.merge(merged[['account_id','month_id', f'{variable}']], trans_df[['account_id','month_id','date']], how = 'left', on = ['account_id','month_id'])
  merged['date'] = pd.to_datetime(merged['date'], errors='coerce').dt.to_period('M').dt.to_timestamp()
  merged = merged.drop_duplicates()
  merged = merged.reset_index(drop = True)


  return merged

def anomalyRanker(trans_df, hit_df, variable, date_value):
          # """
          # AnomalyRanker takes dataframe which contains features for detection, e.g. sum of transaction of sameInOut transactions. Function goes through each customer and detects an anomaly of given feature for that client, e.g. sum_sameInOut of client nr 123. So to wrap up anomaly will be detected only for client 123 and will concern only transactions detected as sum_sameInOut in this example. Later on function counts the anomaly distance from non-anomaly range and rank each transaction in descending order so at the top we can see transactions with highest anomaly.
          # """
          # trans_df = trans_df
          # hit_df = hit_df
          # date_value = date_value
          # variable = variable
          anomalies_rank_df = pd.DataFrame(columns=['account_id','month_id',f'{date_value}',f'{variable}','yhat_lower','yhat_upper','yhat','yreal','anomaly'])

          df = heuristic_hit_across_all_months(trans_df = trans_df, hit_df = hit_df, variable = variable)

          # take account_ids list that were present in hit_df
          account_ids = list(hit_df['account_id'].unique())
          account_ids.sort()

          for i in account_ids:
              temp_df = df[df['account_id'] == i].loc[:, ['account_id','month_id',f'{date_value}',f'{variable}']]

              if temp_df.shape[0] > 2:
                  prophet_df = temp_df.loc[:, [f'{date_value}',f'{variable}']]
                  prophet_df.rename(columns={f'{date_value}':'ds', f'{variable}':'y'}, inplace=True)

                  model = Prophet(daily_seasonality=False, yearly_seasonality=False, weekly_seasonality=False,
                                  interval_width=0.95, changepoint_range=0.8)
                  model.fit(prophet_df)

                  forecast = model.predict(prophet_df)
                  forecast['yreal'] = prophet_df['y'].tolist()
                  forecast['anomaly'] = 0
                  forecast.loc[forecast['yreal'] > forecast['yhat_upper'], 'anomaly'] = 1
                  forecast.loc[forecast['yreal'] < forecast['yhat_lower'], 'anomaly'] = 1

                  temp_df[['yhat_lower', 'yhat_upper', 'yhat', 'yreal', 'anomaly']] = forecast[['yhat_lower', 'yhat_upper', 'yhat', 'yreal', 'anomaly']].values

                  # Select only anomalies
                  # temp_df = temp_df[temp_df['anomaly']==1].reset_index(drop=True)
                  temp_df = temp_df.reset_index(drop = True)

                  anomalies_rank_df = pd.concat([anomalies_rank_df, temp_df], ignore_index = True)

          anomalies_rank_df['anomaly_rank'] = anomalies_rank_df.loc[:, ['yhat', 'yreal']].apply(lambda x: round(abs(x[0]-x[1]), 5), axis=1)
          anomalies_rank_df.sort_values(by='anomaly_rank', ascending=False, inplace=True)
          anomalies_rank_df.reset_index(drop=True, inplace=True)

          return anomalies_rank_df

def anomaly_plot(trans_df, hit_df, variable, date_value,id):

    """
    The anomaly_plot function takes a Pandas dataframe df and two strings variable and id.
    It creates a Prophet model using the Prophet class from the fbprophet library with
    specific settings for daily, yearly, and weekly seasonality, and a changepoint range of 0.8.
    The function then generates a forecast for the variable column of the df dataframe
    for the specified id using the fitted model. The function then marks any anomalies detected
    in the forecast by checking if the actual values yreal fall outside the predicted range yhat_lower and yhat_upper.
    Finally, the function generates a scatter plot using the plotly library, with actual yreal values on the y-axis,
    forecasted ds values on the x-axis, and anomalies marked in blue. The title and formatting of the plot are also
    customized using the plotly functions. The function returns the plot.
    """

    df = heuristic_hit_across_all_months(trans_df = trans_df, hit_df = hit_df, variable = variable)

    # Filter main_df through given id
    temp_df = df.loc[df['account_id'] == id]
    print(temp_df)
    if temp_df.shape[0] > 2:

      prophet_df = temp_df.loc[:,['{}'.format(date_value),'{}'.format(variable)]].rename(columns = {'{}'.format(date_value):'ds', '{}'.format(variable):'y'})
      model = Prophet(daily_seasonality=False, yearly_seasonality=False, weekly_seasonality=False,
                          interval_width=0.95, changepoint_range=0.8).fit(prophet_df)

      forecast = model.predict(prophet_df)
      forecast['yreal'] = prophet_df['y'].tolist()
      forecast['anomaly'] = ((forecast['yreal'] > forecast['yhat_upper']) | (forecast['yreal'] < forecast['yhat_lower'])).astype(int)

        # Adding full range of dates between start and end date
      start = forecast['ds'].min()
      end = forecast['ds'].max()
      idx = pd.DataFrame(pd.date_range(start=start, end=end, freq='MS'), columns = ['date'])
      forecast = pd.merge(forecast, idx, how = 'right', left_on = 'ds', right_on = 'date')


      # Merging month_id
      # forecast = pd.merge(forecast, hit_df, how = 'left', on = 'date')
      decode_month_id(forecast)
      # print(forecast)

      x = forecast['date'].astype(str) + '_month_id_' + forecast['month_id'].astype(str)

      plot = px.scatter(forecast,
                            x=x,
                            y='yreal',
                            color='anomaly',
                            title='Anomaly detection for monthly {} variable for client {}'.format(variable,id),
                            template='plotly_dark',
                            width=1300,
                            height=700,
                            labels={
                                    "x": "time interval",
                                    "yreal": "{}".format(variable)
                                    },
                          color_continuous_scale='Agsunset',
                          color_discrete_map={'0': 'blue', '1': 'red'})
      plot.update_traces(textposition="bottom right")
      return plot
    else:
      temp_df = hit_df.loc[hit_df['account_id']==id]
      start = temp_df['date'].min()
      end = temp_df['date'].max()
      idx = pd.DataFrame(pd.date_range(start=start, end=end, freq='MS'), columns = ['date'])
      # # Merging month_id
      hit_df = pd.merge(temp_df, idx, how = 'right', left_on = 'date', right_on = 'date')


      x = temp_df['date'].astype(str) + '_month_id_' + temp_df['month_id'].astype(str)

      plot = px.scatter(temp_df,
                        x=x,
                        y='{}'.format(variable),
                        title='No anomalies of monthly {} were found for client {} / All values of monthly {} for client {}'.format(variable, id, variable, id),
                        template='plotly_dark',
                        color = 'anomaly',
                        width=1300,
                        height=700,
                        labels={
                                "x": "time interval",
                                "yreal": "{}".format(variable)
                               },
                        color_continuous_scale='Agsunset',
                        color_discrete_map={'0': 'blue', '1': 'red'})
      plot.update_traces(textposition="bottom right")

      return plot
      
def prioritization_df(df, value):
    """
    Returns dataframe sorted descending by declared value.
    """
    prioritization_df = df.sort_values(by = '{}'.format(value), ascending = True)
    prioritization_df.reset_index(drop = True, inplace = True)
    return prioritization_df

def history_plot(df, x_value, y_value, client_id):
    
    """
    Returns time series for given df and given value for given client_id
    """

    temp_df = df.loc[df['account_id']==client_id]
    plot = px.scatter(temp_df,
                  x='{}'.format(x_value),
                  y='{}'.format(y_value),
                  width=950,
                  title='Amount of {} per {} for client {}'.format(y_value, x_value, client_id),
                  template='plotly_dark')
    plot.update_traces(text=[])

    return plot

def plot(trans_df, hit_df, form_key, time_interval_column, heuristic, anom_prioritization_df, debits_credits_split = False):
      """Plot of certain customer shows distribution of selected variable."""
      with st.form(form_key):
        
        if debits_credits_split:
          anom_rankVariable_value = st.selectbox("Variable:", ("Select variable","sum_debits_{}".format(heuristic), 'sum_credits_{}'.format(heuristic),"count_{}".format(heuristic)))
        else:
          # Create dropdown list
          anom_rankVariable_value = st.selectbox("Variable:", ("Select variable","sum_{}".format(heuristic), "count_{}".format(heuristic)))

        # Create a number input field
        anom_accountId_list = sorted(anom_prioritization_df['account_id'].unique())
        anom_accountId_list.insert(0,'Select account_id')
        anom_accountId_value = st.selectbox("Account ID:", anom_accountId_list)

        # Freeze the program until the "Submit" button is clicked and a valid option is selected
        anom_submitButton_component = st.form_submit_button("Submit")

        # Perform computations and display the result when the "Submit" button is clicked
        if anom_submitButton_component and anom_rankVariable_value != "Choose an option" and anom_accountId_value != "Choose an option":

            anom_anomalyPlot_plot = anomaly_plot(trans_df = trans_df,
                                                 hit_df = hit_df, 
                                                 variable = anom_rankVariable_value, 
                                                 date_value = '{}'.format(time_interval_column), 
                                                 id = anom_accountId_value)
          
            st.plotly_chart(anom_anomalyPlot_plot,use_container_width=True)

        else:
            
            st.write('Select options and submit')

class Variable_size_prioritization:
    def __init__(self, df, heuristic, time_interval_column, form_key, sum_debits = False):
        self.df = df
        self.heuristic = heuristic
        self.time_interval_column = time_interval_column
        self.form_key = form_key
        self.var_prioritization_df = self.data_frame()
        self.sum_debits = sum_debits
        self.var_rankVariable_value = "Choose an option"
        self.var_accountId_value = "Choose an option"
        self.submit = False

    def data_frame(self):
      df = self.df

      var_prioritization_df = prioritization_df(df, 'account_id')

      # st.dataframe(var_prioritization_df)

      return var_prioritization_df

    def plot(self):
      df = self.df
      heuristic = self.heuristic
      time_interval_column = self.time_interval_column
      form_key = self.form_key
      var_prioritization_df = self.var_prioritization_df
      sum_debits = self.sum_debits

      # with st.form(form_key):
      # indend

      # Create dropdown list
      # if sum_debits:
      #     self.var_rankVariable_value = st.selectbox("Variable:", ("Select variable","sum_debits_{}".format(heuristic), "sum_credits_{}".format(heuristic), "count_{}".format(heuristic)))
      # else:
      #     self.var_rankVariable_value = st.selectbox("Variable:", ("Select variable","sum_{}".format(heuristic), "count_{}".format(heuristic)))

        # Create a number input field
      self.var_accountId_list = sorted(var_prioritization_df['account_id'].unique())
      self.var_accountId_list.insert(0,'Select account_id')
      # self.var_accountId_value = st.selectbox("Account ID", self.var_accountId_list)

      # Freeze the program until the "Submit" button is clicked and a valid option is selected
      # self.submit = st.form_submit_button("Submit")

      # Perform computations and display the result when the "Submit" button is clicked
      # if self.submit and self.var_rankVariable_value != "Choose an option" and self.var_accountId_value != "Choose an option": # here program not working
      self.var_historyPlot_plot = history_plot(df, time_interval_column, self.var_rankVariable_value, self.var_accountId_value)
          # st.plotly_chart(self.var_historyPlot_plot)  # Display the plot using plotly_chart
      # else:
          # st.write('Select options and submit')
          # pass

# Single sum anomaly df
def anomaly_df_s_sum(trans_df, hit_df, heuristic, time_interval_column):

      # sum_ATM
      anom_sumPrioritization_df = anomalyRanker(trans_df = trans_df, hit_df = hit_df, date_value = time_interval_column, variable = 'sum_{}'.format(heuristic))
      # anom_sumPrioritization_df = anom_sumPrioritization_instance.run()
      anom_sumPrioritization_df = anom_sumPrioritization_df[['account_id',
                                                              'month_id',
                                                              '{}'.format(time_interval_column),
                                                              'anomaly',
                                                              'anomaly_rank']]
      anom_sumPrioritization_df.rename(columns = {'anomaly':'sum_{}_anomaly'.format(heuristic),
                                                    'anomaly_rank':'sum_{}_anomaly_score'.format(heuristic)},
                                                    inplace = True)

      # count_ATM
      anom_countPrioritization_df = anomalyRanker(trans_df = trans_df, hit_df = hit_df, date_value = time_interval_column, variable = 'count_{}'.format(heuristic))
      anom_countPrioritization_df = anom_countPrioritization_df[['account_id',
                                                                  'month_id',
                                                                  '{}'.format(time_interval_column),
                                                                  'anomaly',
                                                                  'anomaly_rank']]
      anom_countPrioritization_df.rename(columns = {'anomaly':'count_{}_anomaly'.format(heuristic),
                                                    'anomaly_rank':'count_{}_anomaly_score'.format(heuristic)},
                                         inplace = True)

      # merge both dfs
      anom_prioritization_df = pd.merge(anom_sumPrioritization_df,
                                          anom_countPrioritization_df,
                                          on = ['account_id','month_id','{}'.format(time_interval_column)],
                                          how = 'outer')
      anom_prioritization_df = anom_prioritization_df.loc[(anom_prioritization_df['sum_{}_anomaly'.format(heuristic)] == 1) | (anom_prioritization_df['count_{}_anomaly'.format(heuristic)] == 1), :]
      anom_prioritization_df.reset_index(drop = True, inplace = True)

      # Change all anomaly scores to 0 where anomaly was not detected. Anomaly is when y_true > yhat_upper or y_true < yhat_lowe. So there can be high anomaly score while the transaction is not anomaly itself, thus to avoid confution those anomaly scores are turned to 0
      anom_prioritization_df['sum_{}_anomaly_score'.format(heuristic)] = anom_prioritization_df.apply(lambda row: 0 if row['sum_{}_anomaly'.format(heuristic)] == 0 else row['sum_{}_anomaly_score'.format(heuristic)], axis=1)
      anom_prioritization_df['count_{}_anomaly_score'.format(heuristic)] = anom_prioritization_df.apply(lambda row: 0 if row['count_{}_anomaly'.format(heuristic)] == 0 else row['count_{}_anomaly_score'.format(heuristic)], axis=1)

      if len(anom_prioritization_df) > 0:
        # Standarize anomaly scores for sum and count
        # Define the desired range (0 to 100)
        desired_min = 0
        desired_max = 100
        # Initialize the MinMaxScaler with the desired range
        scaler = MinMaxScaler(feature_range=(desired_min, desired_max))

        # Extract the column you want to standardize
        column_to_standardize = anom_prioritization_df['sum_{}_anomaly_score'.format(heuristic)].values.reshape(-1, 1)
        # Fit and transform the column
        anom_prioritization_df['sum_{}_anomaly_score'.format(heuristic)] = scaler.fit_transform(column_to_standardize)

        # Extract the column you want to standardize
        column_to_standardize = anom_prioritization_df['count_{}_anomaly_score'.format(heuristic)].values.reshape(-1, 1)
        # Fit and transform the column
        anom_prioritization_df['count_{}_anomaly_score'.format(heuristic)] = scaler.fit_transform(column_to_standardize)


        # Round anomaly scores
        anom_prioritization_df['sum_{}_anomaly_score'.format(heuristic)] = anom_prioritization_df['sum_{}_anomaly_score'.format(heuristic)].round(decimals=2)
        anom_prioritization_df['count_{}_anomaly_score'.format(heuristic)] = anom_prioritization_df['count_{}_anomaly_score'.format(heuristic)].round(decimals=2)


        # Sort table by account_id
        anom_prioritization_df = anom_prioritization_df.sort_values(by='account_id')

        # st.dataframe(anom_prioritization_df)

        return anom_prioritization_df

      else:

        return f'No anomalies were found in either sum_{heuristic} or count_{heuristic} for all account_ids'

# Double sum anomaly df with divide into sum_credit and sum_debit
def anomaly_df_d_sum(trans_df, hit_df, heuristic, time_interval_column):

      # sum_credits_heuristic
      anom_sumCreditsPrioritization_df = anomalyRanker(trans_df = trans_df, hit_df = hit_df, date_value = time_interval_column, variable = 'sum_credits_{}'.format(heuristic))
      anom_sumCreditsPrioritization_df = anom_sumCreditsPrioritization_df[['account_id',
                                                              'month_id',
                                                              '{}'.format(time_interval_column),
                                                              'anomaly',
                                                              'anomaly_rank']]
      anom_sumCreditsPrioritization_df.rename(columns = {'anomaly':'sum_credits_{}_anomaly'.format(heuristic),
                                                          'anomaly_rank':'sum_credits_{}_anomaly_score'.format(heuristic)},
                                                          inplace = True)

      # sum_debits_heuristic
      anom_sumDebitsPrioritization_df = anomalyRanker(trans_df = trans_df, hit_df = hit_df, date_value = time_interval_column, variable = 'sum_debits_{}'.format(heuristic))
      anom_sumDebitsPrioritization_df = anom_sumDebitsPrioritization_df[['account_id',
                                                                            'month_id',
                                                                            '{}'.format(time_interval_column),
                                                                            'anomaly',
                                                                            'anomaly_rank']]
      anom_sumDebitsPrioritization_df.rename(columns = {'anomaly':'sum_debits_{}_anomaly'.format(heuristic),
                                                          'anomaly_rank':'sum_debits_{}_anomaly_score'.format(heuristic)},
                                                          inplace = True)

      # count_heuristic
      anom_countPrioritization_df = anomalyRanker(trans_df = trans_df, hit_df = hit_df, date_value = time_interval_column, variable = 'count_{}'.format(heuristic))
      anom_countPrioritization_df = anom_countPrioritization_df[['account_id',
                                                                  'month_id',
                                                                  '{}'.format(time_interval_column),
                                                                  'anomaly',
                                                                  'anomaly_rank']]
      anom_countPrioritization_df.rename(columns = {'anomaly':'count_{}_anomaly'.format(heuristic),
                                                      'anomaly_rank':'count_{}_anomaly_score'.format(heuristic)},
                                                inplace = True)

      # merge all dfs
      anom_sumsPrioritization_df = pd.merge(anom_sumDebitsPrioritization_df,
                                          anom_sumCreditsPrioritization_df,
                                          on = ['account_id','month_id','{}'.format(time_interval_column)],
                                          how = 'outer')

      anom_prioritization_df = pd.merge(anom_sumsPrioritization_df,
                                          anom_countPrioritization_df,
                                          on = ['account_id','month_id','{}'.format(time_interval_column)],
                                          how = 'outer')


      anom_prioritization_df = anom_prioritization_df.loc[(anom_prioritization_df['sum_debits_{}_anomaly'.format(heuristic)] == 1) | (anom_prioritization_df['sum_credits_{}_anomaly'.format(heuristic)] == 1) | (anom_prioritization_df['count_{}_anomaly'.format(heuristic)] == 1), :]
      anom_prioritization_df.reset_index(drop = True, inplace = True)
      anom_prioritization_df.fillna(0, inplace = True)
      # st.dataframe(anom_prioritization_df)

      return anom_prioritization_df

