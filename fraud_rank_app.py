# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import numpy as np
from sklearn import preprocessing
from datetime import datetime
from prophet import Prophet
# from fbprophet import Prophet
from datetime import datetime
import plotly.express as px

st.set_page_config(layout="wide")

def center_data_frame(df):
    # Center align the data frame using custom CSS
    centered_css = """
        <style>
        .dataframe {
            margin: 0 auto;
            text-align: center;
        }
        </style>
    """
    st.markdown(centered_css, unsafe_allow_html=True)
    st.dataframe(df)

def info_button_var(key):
    button_style = """
        <style>
            .info-button {
                background-color: #3498db;
                color: #ffffff;
                border: none;
                padding: 5px 10px;
                text-align: center;
                text-decoration: none;
                display: inline-block;
                font-size: 14px;
                margin: 4px 2px;
                transition-duration: 0.4s;
                cursor: pointer;
                border-radius: 5px;
            }
            .info-button:hover {
                background-color: #45a049;
                color: white;
            }
        </style>
    """
    st.markdown(button_style, unsafe_allow_html=True)

    button_clicked = st.button("ℹ️", key=key)
    
    if button_clicked:
        st.info("""Hit Run button and remember to click on column title by which you want to sort the table. 
                 That's how you will know which account_id has highest value of given variable. Then simply 
                 select variable and account_id in dropdown lists to see the variable plot.""")

        close_button_clicked = st.button("❌")
        if close_button_clicked:
            st.empty()

def info_button_anom(key):
    button_style = """
        <style>
            .info-button {
                background-color: #3498db;
                color: #ffffff;
                border: none;
                padding: 5px 10px;
                text-align: center;
                text-decoration: none;
                display: inline-block;
                font-size: 14px;
                margin: 4px 2px;
                transition-duration: 0.4s;
                cursor: pointer;
                border-radius: 5px;
            }
            .info-button:hover {
                background-color: #45a049;
                color: white;
            }
        </style>
    """
    st.markdown(button_style, unsafe_allow_html=True)

    button_clicked = st.button("ℹ️", key=key)
    
    if button_clicked:
        st.info("""Hit Run button and remember to click on column title by which you want to sort the table. 
                 That's how you will know which account_id has highest value of given variable. 
                 It's suggested to sort by sum_variable_anomaly_score or count_variable_anomaly_score columns and see which account_id has highest anomaly score. 
                 Then in dropdown lists simply select given variable and account_id to see the anomlay plot.""")
    
        st.info("""sum_variable_anomaly and count_variable_anomaly columns return binary value. 1 if a transaction was an anomaly for given account_id and 0 if not. 
                 Therefore each rown in Anomaly Prioritization table will have positive value either in sum anomaly or count anomaly column.""")

        close_button_clicked = st.button("❌")
        if close_button_clicked:
            st.empty()
            
# st.tabs(["What is Fraud Rank", "Input Transactions Data","Fraud Detection"])
# "Credit Cards Credentials Theft", "Authorized Push Payments", 'Money Mule Fraud'

tab1, tab2, tab3 = st.tabs(["What Is Fraud Rank?", "Input Data", "Fraud Detection"])

#INTRO
#######################################################################################################
#######################################################################################################
#######################################################################################################
with tab1:
  st.header("Fraud Rank App")

  st.write(
  """Fraud Rank is custom model that identifies transactions that are suspicious and rank them. The ranking is based on one of two fetures the anomaly size (Anomaly Size Prioritization) or variable size (Variable Size Prioritization).

  **Anomaly Size Prioritization**

  Let's say that one customer have 2 up to 4 ATM withdrawals each month. One month he had 9 ATM withdrawal. That is an anomaly, the bigger anomaly the higher rank.

  **Variable Size Prioritization**

  User has also possibility of defining each fraud detection heuristic not by anomaly but by examined feature. In above example those features would be ATM withdrawal count or ATM withdrawal sum. So e.g. the bigger ATM withdrawal count the higher rank. The choice which ranking or mix of them should be used belongs to user.

  **Fraud Types**

  At the moment Fraud Rank provides detection of 3 fraud types

  * Credit Cards Credential Theft
  * Authorized Push Payments
  * Money Mule Fraud
  
  **App Usage**

  At first pick dataset. Both datasets have same source, small dataset will process quickly but some of the plots may don't show up any datapoints, you can observe this especially in Anomaly Size Prioritization, that's simply due to the fact that there wasn't any anomaly detected within small dataset. However, small dataset is fast, you can use this one to quickly see how the app is working. For full scope you want to pick full dataset. Just keep in mind that this one will process much longer due to over 1M transactions. 
  
  After you pick dataset it's time to pick a hueristic. Then select what type of rank you do prefer: Variable Size Prioritization or Anomaly Size Prioritization.
  
  Remember to get acknowledged with heuristic specification and hit run, you will see table with sum and count columns. It's suggested to hit on count or sum columns name to sort table accordingly. 
  
  Let's say you want to define who has the highest anomaly score of count_ATM. You'd go to Fraud Detection tab, extend Credit Cards Credential Theft field, Pick Anomaly Size Prioritization tab, hit Run Credit Cards Anomaly Prioritization. From now on you can see table, click on count_ATM_anomaly_score column and sort table accordingly to this column in descending order. See what account_id appears at the top and select this account_id in bottom dropdown list, on top dropdown list pick count_ATM then click submit. You will see plot with count_ATM time series for selected account_id. You can repeat the process for every heuristic. 

  **Note**
  
  Fraud Rank is not a tool for defining customers that are frauds or were victims of fraud activities but it's a tool for prioritizng cases for AML agents' investigation and for banks trying to prevent fraud activity on the fly. Nowadays we experience more and more transactions each month, which makes impossible to verify all cases by human. We're also convinced that humans are crucial for detecting frauds, and can't be fully replaced by machines. However, machines are becoming more and more useful making AML agents' and banks' work easier, more efficient and faster.
  
  # **Creators**
  
  # * Adrian S. Kazi, data science, ETL pipeline, model adjustments, ad94kaz@gmail.com
  # * Patryk Kurek, back-end development and streamlit adjustments
  # * Agnieszka Michalik, business analyst
  # * Jakub Bandura, AML investigator"""
  )

with tab2:
#DATA
#######################################################################################################
#######################################################################################################
#######################################################################################################

  """# Data"""

  st.markdown("""For Fraud Rank App exemplary data was used. Data comes from Berka Czech bank and are actual data of customers' transactions. For further processing you can use 2 types of datasets:""")
  
  st.markdown('* Small Berka Dataset (recommended for app presentation) - faster processing, and less realistic dataset')
  st.markdown('* Full Berka Dataset (over 1M transactions it might take up to 10 m to process each rule to) - longer processing, and more realistic dataset')
  # st.markdown('Your Own Dataset - if you wish to pick your own transactions dataset please contact me via mail ad94kaz@gmail.com')

  st.divider()

  # small_dataset = st.button('Small Dataset')
  # full_dataset = st.button ('Full Dataset') 
  # # own_dataset = uploaded_file = st.file_uploader("Use Own Dataset (CSV)", type=["csv"])

  # trans = pd.read_csv('./Data/transactions_small.csv')

  # # if small_dataset:
  # #   trans = pd.read_csv('/Users/adriankazi/Desktop/Projekty IT/Fraud Rank APP/1. Preprocessed datasets/transactions/transactions_.csv')

  # if full_dataset:
  #   trans = pd.read_csv('./Data/transactions_.csv')

  # if own_dataset:
  # #   trans = pd.read_csv(own_dataset)

  # Display radio button for dataset selection
  trans = pd.read_csv('./Data/transactions_small.csv')
    
  dataset_choice = st.radio("Select Dataset:", ("Small Dataset", "Full Dataset"))

  # Define a function to handle the dataset selection and loading
  def load_dataset():
        if dataset_choice == "Small Dataset":
            return pd.read_csv('./Data/transactions_small.csv')
        elif dataset_choice == "Full Dataset":
            return pd.read_csv('./Data/transactions_.csv')
        else:
            return None
    
  # Display the submit button
  if st.button("Submit Dataset"):
    trans = load_dataset()

  st.dataframe(trans)

  # st.markdown("Some quick data exploratory analysis. You can find here how many rows have empty values or what data types each column includes.")

  df = trans.copy()
  # nan_values_df = pd.DataFrame(columns = ['% of NaN values'],data = df.isna().sum()/len(df))
  # nan_values_df['% of NaN values'] = nan_values_df['% of NaN values'].apply(lambda x: round(x * 100,3))
  # nan_values_df

  # df_info = pd.DataFrame(df.info())
  # st.dataframe(df_info)

  def encode_month_id(trans_df):
    # Label encodes month_id based on all dates available within the transaction dataset
    global month_id_encoder
    trans['date'] = pd.to_datetime(trans['date'])
    trans['date_first_month'] = trans['date'].apply(lambda x: datetime(year = x.year, month = x.month, day = 1)) # 1 dzień miesiąca
    month_id_encoder = preprocessing.LabelEncoder() # label encoder
    trans['month_id'] = month_id_encoder.fit_transform(trans['date_first_month'])
    trans.drop('date_first_month', axis=1, inplace=True)
    return trans

  def decode_month_id(df):
    # Label decodes month_id based on all dates available within the transaction dataset
    df['date'] = pd.to_datetime(df['date'])
    df['date_first_month'] = df['date'].apply(lambda x: datetime(year = x.year, month = x.month, day = 1)) # 1 dzień miesiąca
    df['month_id'] = month_id_encoder.transform(df['date_first_month'])
    df.drop('date_first_month', axis=1, inplace=True)
    return df

  encode_month_id(trans)

  decode_month_id(trans)

with tab3:
  #PRIORITIZING AND PLOTTING FUNCTIONS
  #######################################################################################################
  #######################################################################################################
  #######################################################################################################

  """# Fraud Detection"""

  class AnomalyRanker:
    # """
    # AnomalyRanker takes dataframe which contains features for detection, e.g. sum of transaction of sameInOut transactions. Function goes through each customer and detects an anomaly of given feature for that client, e.g. sum_sameInOut of client nr 123. So to wrap up anomaly will be detected only for client 123 and will concern only transactions detected as sum_sameInOut in this example. Later on function counts the anomaly distance from non-anomaly range and rank each transaction in descending order so at the top we can see transactions with highest anomaly.
    # """
    def __init__(self, hit_df, variable, date_value):
          self.df = hit_df
          self.date_value = date_value
        # from master df take only hit account_id's
          # self.df = pd.merge(df.loc[df['account_id'].isin(hit_df['account_id'].unique())].sort_values(by = 'account_id').reset_index(drop = True),
          #                    hit_df[['account_id','month_id','{}'.format(variable)]],
          #                    how = 'right',
          #                    on = ['account_id','month_id'])
          self.variable = variable
          self.anomalies_rank_df = pd.DataFrame(columns=['account_id','month_id',f'{self.date_value}',f'{variable}','yhat_lower','yhat_upper','yhat','yreal','anomaly'])

    def run(self):
          account_ids = list(self.df['account_id'].unique())
          account_ids.sort()

          for i in account_ids:
              temp_df = self.df[self.df['account_id'] == i].loc[:, ['account_id','month_id',f'{self.date_value}',f'{self.variable}']]

              if temp_df.shape[0] > 2:
                  prophet_df = temp_df.loc[:, [f'{self.date_value}',f'{self.variable}']]
                  prophet_df.rename(columns={f'{self.date_value}':'ds', f'{self.variable}':'y'}, inplace=True)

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

                  self.anomalies_rank_df = pd.concat([self.anomalies_rank_df, temp_df], ignore_index = True)

          self.anomalies_rank_df['anomaly_rank'] = self.anomalies_rank_df.loc[:, ['yhat', 'yreal']].apply(lambda x: round(abs(x[0]-x[1]), 5), axis=1)
          self.anomalies_rank_df.sort_values(by='anomaly_rank', ascending=False, inplace=True)
          self.anomalies_rank_df.reset_index(drop=True, inplace=True)

          return self.anomalies_rank_df

  def anomaly_plot(hit_df, variable, date_value,id):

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

    temp_df = hit_df.loc[hit_df['account_id'] == id]

    if temp_df.shape[0] > 2:

      prophet_df= temp_df.loc[:,['{}'.format(date_value),'{}'.format(variable)]].rename(columns = {'{}'.format(date_value):'ds', '{}'.format(variable):'y'})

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
      print(forecast)

      x = forecast['date'].astype(str) + '_month_id_' + forecast['month_id'].astype(str)

      plot = px.scatter(forecast,
                            x=x,
                            y='yreal',
                            color='anomaly',
                            color_continuous_scale='Bluyl',
                            title='Anomaly detection for monthly {} variable for client {}'.format(variable,id),
                            template='plotly_dark',
                            width=1300,
                            height=700,
                            labels={
                                      "x": "time interval",
                                      "yreal": "{}".format(variable)
                                      },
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
                        width=1300,
                        height=700,
                        labels={
                                    "x": "time interval",
                                    "yreal": "{}".format(variable)
                                    },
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

  import plotly.express as px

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

  #DISPLAY FUNCTIONS
  #######################################################################################################
  #######################################################################################################
  #######################################################################################################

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

      st.dataframe(var_prioritization_df)

      return var_prioritization_df

    def plot(self):
      df = self.df
      heuristic = self.heuristic
      time_interval_column = self.time_interval_column
      form_key = self.form_key
      var_prioritization_df = self.var_prioritization_df
      sum_debits = self.sum_debits

      with st.form(form_key):
          
        # Create dropdown list
        if sum_debits:
          self.var_rankVariable_value = st.selectbox("Variable:", ("Select variable","sum_debits_{}".format(heuristic), "sum_credits_{}".format(heuristic), "count_{}".format(heuristic)))
        else:
          self.var_rankVariable_value = st.selectbox("Variable:", ("Select variable","sum_{}".format(heuristic), "count_{}".format(heuristic)))

        # Create a number input field
        self.var_accountId_list = sorted(var_prioritization_df['account_id'].unique())
        self.var_accountId_list.insert(0,'Select account_id')
        self.var_accountId_value = st.selectbox("Account ID", self.var_accountId_list)

        # Freeze the program until the "Submit" button is clicked and a valid option is selected
        self.submit = st.form_submit_button("Submit")

        # Perform computations and display the result when the "Submit" button is clicked
        if self.submit and self.var_rankVariable_value != "Choose an option" and self.var_accountId_value != "Choose an option": # here program not working
          self.var_historyPlot_plot = history_plot(df, time_interval_column, self.var_rankVariable_value, self.var_accountId_value) 
          st.plotly_chart(self.var_historyPlot_plot)  # Display the plot using plotly_chart
        else:
          st.write('Select options and submit')

  class Anomaly_size_prioritization:
    def __init__(self, df, heuristic, time_interval_column, form_key, sum_debits = False):
      self.df = df
      self.heuristic = heuristic
      self.time_interval_column = time_interval_column
      self.form_key = form_key
      self.sum_debits = sum_debits
      self.anom_prioritization_df = self.data_frame()

    def data_frame(self):
      df = self.df
      heuristic = self.heuristic
      time_interval_column = self.time_interval_column
      sum_debits = self.sum_debits

      if sum_debits:
        # sum_credits_heuristic
        anom_sumCreditsPrioritization_instance = AnomalyRanker(hit_df = df, date_value = time_interval_column, variable = 'sum_credits_{}'.format(heuristic))
        anom_sumCreditsPrioritization_df = anom_sumCreditsPrioritization_instance.run()
        anom_sumCreditsPrioritization_df = anom_sumCreditsPrioritization_df[['account_id',
                                                              'month_id',
                                                              '{}'.format(time_interval_column),
                                                              'anomaly',
                                                              'anomaly_rank']]
        anom_sumCreditsPrioritization_df.rename(columns = {'anomaly':'sum_credits_{}_anomaly'.format(heuristic),
                                                          'anomaly_rank':'sum_credits_{}_anomaly_score'.format(heuristic)},
                                                          inplace = True)
        
        # sum_debits_heuristic
        anom_sumDebitsPrioritization_instance = AnomalyRanker(hit_df = df, date_value = time_interval_column, variable = 'sum_debits_{}'.format(heuristic))
        anom_sumDebitsPrioritization_df = anom_sumDebitsPrioritization_instance.run()
        anom_sumDebitsPrioritization_df = anom_sumDebitsPrioritization_df[['account_id',
                                                                            'month_id',
                                                                            '{}'.format(time_interval_column),
                                                                            'anomaly',
                                                                            'anomaly_rank']]
        anom_sumDebitsPrioritization_df.rename(columns = {'anomaly':'sum_debits_{}_anomaly'.format(heuristic),
                                                          'anomaly_rank':'sum_debits_{}_anomaly_score'.format(heuristic)},
                                                          inplace = True)

        # count_heuristic
        anom_countPrioritization_instance = AnomalyRanker(hit_df = df, date_value = time_interval_column, variable = 'count_{}'.format(heuristic))
        anom_countPrioritization_df = anom_countPrioritization_instance.run()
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

        st.dataframe(anom_prioritization_df)

        return anom_prioritization_df
      else:
        # sum_ATM
        anom_sumPrioritization_instance = AnomalyRanker(hit_df = df, date_value = time_interval_column, variable = 'sum_{}'.format(heuristic))
        anom_sumPrioritization_df = anom_sumPrioritization_instance.run()
        anom_sumPrioritization_df = anom_sumPrioritization_df[['account_id',
                                                              'month_id',
                                                              '{}'.format(time_interval_column),
                                                              'anomaly',
                                                              'anomaly_rank']]
        anom_sumPrioritization_df.rename(columns = {'anomaly':'sum_{}_anomaly'.format(heuristic),
                                                    'anomaly_rank':'sum_{}_anomaly_score'.format(heuristic)},
                                                    inplace = True)

        # count_ATM
        anom_countPrioritization_instance = AnomalyRanker(hit_df = df, date_value = time_interval_column, variable = 'count_{}'.format(heuristic))
        anom_countPrioritization_df = anom_countPrioritization_instance.run()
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

        st.dataframe(anom_prioritization_df)

        return anom_prioritization_df

    def plot(self):
      """Plot of certain customer shows distribution of selected variable."""
      df = self.df
      form_key = self.form_key
      time_interval_column = self.time_interval_column
      heuristic = self.heuristic
      sum_debits = self.sum_debits
      anom_prioritization_df = self.anom_prioritization_df

      """Plot of certain customer shows distribution of selected variable."""
      with st.form(form_key):
        
        if sum_debits:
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

            anom_anomalyPlot_plot = anomaly_plot(hit_df = df, 
                                                variable = anom_rankVariable_value, 
                                                date_value = '{}'.format(time_interval_column), 
                                                id = anom_accountId_value)
          
            st.plotly_chart(anom_anomalyPlot_plot)

        else:
            
            st.write('Select options and submit')

  #HEURISTICS
  #######################################################################################################
  #######################################################################################################
  #######################################################################################################

  with st.expander("Credit Cards Credential Theft"):

    #CREDIT CARDS
    #######################################################################################################
    #######################################################################################################

    #ATM
    #######################################################################################################

    """## Credit Cards"""

    """### Heuristic"""
    st.markdown("""In Credit Cards fraud we're trying to find anomalies in ATM withdrawals. 
               The assumption is that each customer have similar ATM withdrawals' count and sum throughout the month. 
               For most people it's usual to withradw similar amount similar times over one month.
               That's why below Credit Cards fraud detection function 
               tries to identify anomalies in both count and sum of ATM withdrawals in monthly 
               periods for each customer separately. High anomaly in ATM withdrawals can 
               indicate about Credit Card credential theft, since it doesn't fit to behavioral 
               model of certain client.""")

    """### Variables"""
    st.markdown("""Model takes each account_id and quantify distribution of customer's ATM withdrawals in terms of count and sum over the month (atm_count and atm_sum).
               If a customer has atm_count = 5, that means in one month he withdrew cash 5 times from ATM. For Anomaly Size Prioritization model 
               looks for anomalies in either count or sum, for Variable Size Prioritization it simply
               show the plot of sum or count of ATM withdrawals.""")

    # Hyperparameters
    # None
    
    import pandas as pd

    def ATM(df: pd.DataFrame) -> pd.DataFrame:
        # """
        # Returns a DataFrame with columns [account_id, month_id, sum_ATM, count_ATM],
        # containing the total sum and count of ATM withdrawals for each account and month.
        # The input DataFrame df must have columns [account_id, month_id, operation, amount],
        # where the operation column must contain the string 'card withdrawal'.
        # """
        # Filter the DataFrame to include only ATM withdrawals
        df = df[df['operation'] == 'card withdrawal']

        # Group the data by account_id and month_id, and aggregate the sum and count of ATM withdrawals for each group
        ATM_df = df.groupby(['account_id', 'month_id'], as_index=False).agg({'amount': ['sum', 'count'], 'date': 'first'})
        ATM_df.columns = ['account_id', 'month_id', 'sum_ATM', 'count_ATM', 'date']

        # Convert the date column to the first day of each month
        ATM_df['date'] = pd.to_datetime(ATM_df['date']).dt.to_period('M').dt.to_timestamp()

        # Show only clients with at least 1 count_ATM
        ATM_df = ATM_df.loc[ATM_df['count_ATM'] > 0]

        return ATM_df

    atm_df = ATM(df)

    # atm_df

    # atm_df.to_csv('atm_df',header = True, index = False)

    # """ Naming convention for variables: fraudType_method_rank_objectName_objectType"""
    ################################################################################################################################
    tab4, tab5 = st.tabs(["Anomaly Size Prioritization", 'Variable Size Prioritization'])

    #############################################################################################################################
    with tab4:
      """### Anomaly Size Prioritization"""
      info_button_anom('key_1')
      # Create a button to trigger the plot execution
      tab_5_run = st.button("Run Credit Cards Anomaly Prioritization")

      if tab_5_run != None:
        cc_atm_anomalySizePrioritization_instance = Anomaly_size_prioritization(atm_df, 'ATM', 'date', "cc_atm_anom_form_title")
        cc_atm_anomalySizePrioritization_instance.plot()

    #############################################################################################################################
    with tab5:

      """### Variable Size Prioritization"""
      info_button_var('key_4')
      # Create a button to trigger the plot execution
      tab_4_run = st.button("Run Credit Cards Variable Prioritization")

      if tab_4_run != None:
        cc_atm_variableSizePrioritization_instance = Variable_size_prioritization(atm_df, 'ATM', 'date', "cc_atm_var_form_title")
        cc_atm_variableSizePrioritization_instance.plot()

  with st.expander("Authorized Push Payments"):
      #AUTHORIZED PUSH PAYMENTS
      #######################################################################################################
      #######################################################################################################

      #NEW RECIPIENTS
      #######################################################################################################

      """## Authorized Push Payments """
      """### Heuristic"""
      st.markdown("""In this scam, the victim who is bank's client thinks that he has sent money to legit organisation, e.g. Police Department, while in fact money have been sent to fraudster. 
                  Customer is here a victim and was most likely manipulated by fraudsters who impersonate someone. It's important here to find any potential anomalies in transactions sent to new recipients.
                  AML agent should take into account count as well as sum of transactions sent to never seen before recipients""")

      """### Variables"""
      st.markdown("""We're using here 2 variables newRec_count and newRec_sum which are count and sum of transactions sent to new recipients by one account_id within period of one month.""")
      
      """### Hyperparameters"""
      st.markdown("""Before you go define how long should take familiarization, so amount of months in which recipients won't be counted as new ones. 
                   It's good practice to set familiarization months higher than 0, otherwise all bank's customers in their first month will 
                   have newRec value same as value of all recipients of transactions in that month. Keep in mind that the higher value of familiarization 
                   months you set the smaller newRec value will be. Let's say that familiarization months is 3. That would mean all recipients of 
                   transactions from first 3 months for all account_id's will be automatically marked as familiar and won't count as new recipient (newRec) 
                   in the future""")

      class AuthorisedPushPayments:
        def __init__(self, df, familiarization_months = 1):
          self.df = df
          self.temp_df = df[df['recipient_account'] > 0]
          self.fam_months = familiarization_months

        def remove_duplicate_recipients(self):
          non_dups_df = self.grouped_df
          fam_months = self.fam_months

          for account_id in non_dups_df.loc[:,'account_id'].unique().tolist():
            tmp = non_dups_df.loc[non_dups_df['account_id'] == account_id,:]
            # recipients = tmp['recipient_account'].tolist()
            recipients = np.array(tmp['recipient_account'])
            unique_recipients = []
            month_count = 0
            for transaction in recipients:
              month_count += 1
              for i in range(len(transaction)):
                if transaction[i] in unique_recipients:
                  transaction[i] = np.nan
                elif month_count <= fam_months:
                  unique_recipients.append(transaction[i])
                  transaction[i] = np.nan
                else:
                  unique_recipients.append(transaction[i])

          non_dups_df['recipient_account'] = non_dups_df['recipient_account'].apply(lambda x: [i for i in x if not np.isnan(i)])
          return non_dups_df


        # Adding sum_newRec column

        def sum_newRec(self):
          newRec_df = self.grouped_df
          df = self.df

          mask = newRec_df['recipient_account'].apply(lambda x: len(x) >= 1)
          filtered_newRec_df = newRec_df[mask]
          filtered_newRec_df.reset_index(drop = True, inplace = True)

          temp_df = df.loc[(df['recipient_account'] > 0), ['account_id','month_id','amount','recipient_account']]
          temp_df.reset_index(drop = True, inplace = True)

          filtered_newRec_df.loc[:,'sum_newRec'] = filtered_newRec_df.loc[:,['account_id','month_id','amount','recipient_account']].apply(lambda x: self.recipients_transactions_sums(x[0], x[1], x[2], x[3], temp_df), axis = 1)

          self.grouped_df = filtered_newRec_df

          return self.grouped_df

        def recipients_transactions_sums(self, fil_account_id, fil_month_id, fil_amount, fil_recipient_account, temp_df):
          trans_sum = 0
          for rec_acc in fil_recipient_account:
            trans_sum += temp_df.loc[(temp_df.loc[:,'account_id'] == fil_account_id) & (temp_df.loc[:,'month_id'] == fil_month_id) & (temp_df.loc[:,'recipient_account'] == rec_acc), 'amount'].reset_index(drop = True)[0]

          return trans_sum


        # Adding count_newRec column

        def count_newRec(self):
          grouped_df = self.grouped_df
          grouped_df.loc[:,'count_newRec'] = grouped_df.loc[:,'recipient_account'].apply(lambda x: len(x))
          self.grouped_df = grouped_df

          return grouped_df

        def run(self, aggregation='sum'):
          self.grouped_df = self.temp_df.groupby(['account_id', 'month_id']).agg({
              'date': 'first',
              'amount': aggregation,
              'recipient_account': (lambda x: list(x.unique()))
          })
          self.grouped_df.reset_index(inplace=True)

          self.remove_duplicate_recipients()
          self.sum_newRec()
          self.count_newRec()

          self.grouped_df.rename(columns = {'recipient_account':'new_recipient_accounts'}, inplace = True)

          self.grouped_df = self.grouped_df.loc[self.grouped_df.loc[:,'count_newRec'] > 0]

          self.grouped_df['date'] = pd.to_datetime(self.grouped_df['date'])

          return self.grouped_df

      #### Amount window slider
      # Use st.number_input to create an input field for floatss
      # Set the minimum and maximum values for the slider
      min_famMonths_value = 0
      max_famMonths_value = 12

      if 'authorized_push_payments_clicked' not in st.session_state:
        st.session_state.authorized_push_payments_clicked = False

      def move_slider():
        st.session_state.authorized_push_payments_clicked = False

      def click_button():
        st.session_state.authorized_push_payments_clicked = True

      # Use st.slider without the 'range' parameter to create the single-value slider
      selected_famMonths = st.slider("Select the familiarization months amount value", min_famMonths_value, max_famMonths_value, min_famMonths_value,on_change=move_slider)

      tab6, tab7 = st.tabs(["Anomaly Size Prioritization", 'Variable Size Prioritization'])
      #####################################################################################################
      with tab6:
        """### Anomaly Size Prioritization"""
        info_button_anom('key_2')
        st.button("Run APP Anomaly Prioritization",on_click=click_button)

        if st.session_state.authorized_push_payments_clicked:
          newRec = AuthorisedPushPayments(df, familiarization_months = selected_famMonths)
          newRec_df = newRec.run()

          cc_newRec_anomalySizePrioritization_instance = Anomaly_size_prioritization(newRec_df, 'newRec', 'date', "cc_newRec_anom_form_title")
          cc_newRec_anomalySizePrioritization_instance.plot()
       #####################################################################################################
      with tab7:
        """### Variable Size Prioritization"""
        info_button_var('key_5')
         #Create a button to trigger the plot execution
        st.button("Run APP Variable Prioritization",on_click=click_button) # this giving true eve 
        if st.session_state.authorized_push_payments_clicked:
          newRec = AuthorisedPushPayments(df, familiarization_months = selected_famMonths)
          newRec_df = newRec.run()

          cc_newRec_variableSizePrioritization_instance = Variable_size_prioritization(newRec_df, 'newRec', 'date', "cc_newRec_var_form_title")
          cc_newRec_variableSizePrioritization_instance.plot()

  with st.expander("Money Mule"):
      #MONEY MULE
      #######################################################################################################
      #######################################################################################################

      #SAME IN OUT
      #######################################################################################################

      """## Money Mules"""

      ### sameInOut Function

      """### Heuristic"""
      st.markdown("""In Money Mule fraud we're looking for activity of customer that shows he's sort of intermediary of transactions, thus we've decided to look for
                     pairs of transactions where one is incoming and second one is outgoing, which in the same time are of the same amount or similar. If a customer receives $200
                     and within short time transfers this 200$ to other recipient we count this as 1 pair. The more pairs, the more suspicious behavior.""")

      """### Variables"""
      st.markdown("""In this heuristic we use 2 variables sameInOut_count and sameInOut_sum which are count and sum of pairs of incoming and outgoing transactions of one account_id within given scope of time and amount difference.""")


      """### Hyperparameters"""
      st.markdown("""Well, similar amount or short time of transfer is not too precise, isn't it? That's why you can adjust those two parameters in sliders below. Let's take a closer
                     look at them.""")
                     
      st.markdown("""Time window value is just a window in which customer needs to receive and then transfer money out to consider it as a hit. If a window value is 5, that means
                     e.g. sameInOut will consider two transactions as a hit if one was incoming, second one was outgoing and both operations were made in scope of 5 days. Be aware that making window value shorter
                     you're limiting range of hits, what may end up with no hits at all. In contrary, selecting to wide window value can return hits for every customer. It's recommended to selec window value from 1 up to 5 days.""")

      st.markdown("""Amount window value is responsible for how incoming and outgoing transactions should be similar to be considered as a hit. If an amount window value is $100 that means $900 incoming transaction and
                     $970 outgoing transaction will be considered as a hit, of course if both operations were made in scope given by Time window value.
                     """)

      """### Note"""
      st.markdown("""Be aware that Money Mule fraud is a bit different from others. Other heuristics assume that bank's client is a victim of a fraud
                     and is not a fraudster himself. Here owner of the account is used as with or without his awareness of being a part of a fraud. 
                     From legal perspective in both cases owner of the account is guilty. From fraud detection perspective we need to change our way of thinking.
                     If the customer can actively participate in the fraud, that means he can control flow of the funds and make bank not aware of fraudulent activity.
                     That's why here is recommended to not rely just on the anomaly detection. Customer could simply set up a new account for fraudulent activity which is 
                     transfering money to legal recipients, by which makes source harder to track and money laundered. If so we won't be able to see an anomaly 
                     because from the start bank's cusotmer had high sameInOut value. Here we need to track high values of sameInOut variable firstly.""")

      # import necessary libraries
      import pandas as pd
      import numpy as np

      # define class SameInOut
      class SameInOut:

        # initialize the class with df (a pandas DataFrame), time_window (an integer), and amount_range (a float)
        def __init__(self, df, time_window, amount_range):
          self.df = df
          self.time_window = time_window
          self.amount_range = amount_range

        # define method date_range
        def date_range(self):
          # get the DataFrame from the class instance
          df = self.df

          # convert the 'date' column to datetime format, and find the minimum and maximum dates
          df['date'] = pd.to_datetime(df['date'])
          self.max_date = df['date'].max()
          self.min_date = df['date'].min()

          # create a date range between the minimum and maximum dates, with a frequency of one day
          self.date_range = pd.date_range(start=self.min_date, end=self.max_date, freq='D')

          # return the date range
          return self.date_range

        # define method windows
        def windows(self):
          # get the time window and date range from the class instance
          time_window = self.time_window
          date_range = self.date_range()
          # get the DataFrame from the class instance
          df = self.df

          # initialize a time window ID and a dictionary to store the window start and end dates
          time_window_id = 0
          window_dict = {}

          # sort the DataFrame by account ID
          df = df.sort_values(by='account_id')

          # create an empty DataFrame to store the same in/out data for each window
          self.sameInOut_df = pd.DataFrame(columns=['account_id', 'time_window_id', 'window_start_date', 'widnow_end_date', 'sum_sameInOut', 'count_sameInOut'])

          # loop over each window in the date range
          for i in range(len(date_range) - time_window + 1):
            # increment the time window ID
            time_window_id += 1
            # find the start and end dates for the current window
            window_start_date = date_range[i:i+(time_window)][0]
            window_end_date = date_range[i:i+(time_window)][-1]

            # add the current window to the window dictionary
            window_dict[time_window_id] = (window_start_date, window_end_date)

          # create a list of dictionaries from the window_dict
          data = [{'time_window_id': k, 'window_start_date': v[0], 'window_end_date': v[1]} for k, v in window_dict.items()]

          # create a DataFrame from the list of dictionaries
          self.window_df = pd.DataFrame(data)

          # return the window DataFrame
          return self.window_df


        def trans(self):
            df = self.df

            self.trans_df = pd.DataFrame()
            trans_df = self.trans_df

            grouped = df[['account_id', 'date', 'amount','type']]
            # Group the data by account_id, date, and type, and sum the amounts
            grouped = grouped.groupby(['account_id', 'date', 'type']).agg({
                'amount':'sum'
            })
            # Reset the index to make the grouped columns regular columns
            grouped = grouped.reset_index()
            # Pivot the data to create separate columns for credits and debits
            trans_df = grouped.pivot(index=['account_id', 'date'], columns='type', values='amount')
            # Rename the columns to 'credit' and 'debit'
            trans_df.columns = ['credit', 'debit']
            # Change all NaNs to 0
            trans_df = trans_df.fillna(0)
            # Reset the index to create columns for account_id and date
            trans_df = trans_df.reset_index()
            # Date to datetime
            trans_df['date'] = pd.to_datetime(trans_df['date'])

            self.trans_df = trans_df

            return self.trans_df


        def hits(self, cols, amount_range):
            credit = cols[0]
            debit = cols[1]

            if abs(credit-debit) <= amount_range and credit != 0 and debit != 0:
              return 1
            else:
              return 0


        def run(self):
            trans_df = self.trans()
            window_df = self.windows()

            # sorting tables for better performance
            trans_df.sort_values(by = ['account_id','date'], inplace = True)
            window_df.sort_values(by = ['time_window_id'], inplace = True)

            self.final_df = pd.DataFrame()
            final_df = self.final_df

            for i, row in window_df.iterrows():
              # merging filtered transactions from trans_df by date and single row from window_df
              new_rows = pd.merge(trans_df.loc[(trans_df['date'] >= row['window_start_date']) & (trans_df['date'] <= row['window_end_date'])], window_df[window_df['time_window_id'] == row['time_window_id']], how = 'cross')
              final_df = pd.concat([final_df, new_rows], ignore_index = True)

              # print(final_df[['credit']].value_counts())
            final_df.reset_index(drop = True, inplace = True)


            final_df.loc[:,'count'] = 1

            final_df = final_df.groupby(['account_id','time_window_id','window_start_date','window_end_date']).agg({
                'credit':'sum',
                'debit':'sum',
                'count':'sum'
            })

            final_df.reset_index(inplace = True)

            final_df['hit'] = final_df[['credit','debit']].apply(lambda row: self.hits(row, amount_range = self.amount_range), axis = 1)

            final_df = final_df.loc[final_df['hit'] == 1]

            final_df.rename(columns = {'credit':'sum_credits_sameInOut',
                                      'debit':'sum_debits_sameInOut',
                                      'count':'count_sameInOut'}, inplace = True)

            final_df = final_df.sort_values(by = 'account_id')

            final_df.reset_index(drop = True, inplace = True)

            # Add month_id
            final_df = pd.merge(final_df, df[['date','month_id']].drop_duplicates().reset_index(drop = True), left_on = 'window_start_date', right_on = 'date', how = 'left')
            final_df = final_df[['account_id', 'month_id','time_window_id','window_start_date','window_end_date','sum_credits_sameInOut','sum_debits_sameInOut','count_sameInOut','hit']]

            self.final_df = final_df

            return self.final_df

      if 'money_mule_clicked' not in st.session_state:
        st.session_state.money_mule_clicked = False

      def move_slider():
        st.session_state.money_mule_clicked = False

      def click_button():
        st.session_state.money_mule_clicked = True

      #### Time window slider
      # Set the minimum and maximum values for the slider
      min_day_value = 1
      max_day_value = 30

      # Use st.slider without the 'range' parameter to create the single-value slider
      selected_time_window = st.slider("Select a time window value", min_day_value, max_day_value, min_day_value,on_change=move_slider)

      #### Amount window slider
      # Use st.number_input to create an input field for floatss
      # Set the minimum and maximum values for the slider
      min_amount_value = 0
      max_amount_value = 1000

      # Use st.slider without the 'range' parameter to create the single-value slider
      selected_amount = st.slider("Select the amount window value", min_amount_value, max_amount_value, min_amount_value,on_change=move_slider)

      #### DF

      # sameInOut = SameInOut(df, time_window = selected_time_window, amount_range = selected_amount)
      # sameInOut_df = sameInOut.run()

      # """ Naming convention for variables: fraudType_method_rank_objectName_objectType"""
      ################################################################################################################################

      tab8, tab9 = st.tabs(["Anomaly Size Prioritization", 'Variable Size Prioritization'])

      with tab8:

        """### Anomaly Size Prioritization"""
        info_button_anom('key_3')
        st.button("Run Money Mule Anomaly Prioritization",on_click=click_button)

        if st.session_state.money_mule_clicked:
          sameInOut = SameInOut(df, time_window = selected_time_window, amount_range = selected_amount)
          sameInOut_df = sameInOut.run()

          mm_sameInOut_anomalySizePrioritization_instance = Anomaly_size_prioritization(sameInOut_df, 'sameInOut', 'window_start_date', "mm_sameInOut_anom_form_title", sum_debits = True)
          mm_sameInOut_anomalySizePrioritization_instance.plot()

      with tab9:

        """### Variable Size Prioritization"""
        info_button_var('key_6')
        st.button("Run Money Mule Variable Prioritization",on_click=click_button)

        if st.session_state.money_mule_clicked:
          sameInOut = SameInOut(df, time_window = selected_time_window, amount_range = selected_amount)
          sameInOut_df = sameInOut.run()

          mm_sameInOut_variableSizePrioritization_instance = Variable_size_prioritization(sameInOut_df, 'sameInOut', 'window_start_date', "mm_sameInOut_var_form_title", sum_debits=True)
          mm_sameInOut_variableSizePrioritization_instance.plot()

        # """ Naming convention for variables: fraudType_method_rank_objectName_objectType"""
        #############################################################################################################################
