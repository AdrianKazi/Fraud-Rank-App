# cc_atm_var_prioritization_df = prioritization_df(atm_df, 'account_id')
# cc_atm_var_prioritization_df

# """Plot of certain customer shows distribution of selected variable."""
# with st.form("cc_atm_var_form_title"):
   
#   # Create dropdown list
#   cc_atm_var_rankVariable_value = st.selectbox("Select an option:", ("Choose an option","sum_ATM", "count_ATM"))

#   # Create a number input field
#   cc_atm_var_accountId_list = sorted(cc_atm_var_prioritization_df['account_id'].unique())
#   cc_atm_var_accountId_list.insert(0,'Choose an option')
#   cc_atm_var_accountId_value = st.selectbox("Select an option:", cc_atm_var_accountId_list)

#   # Freeze the program until the "Submit" button is clicked and a valid option is selected
#   cc_atm_var_submitButton_component = st.form_submit_button("Submit")

#   # Perform computations and display the result when the "Submit" button is clicked
#   if cc_atm_var_submitButton_component and cc_atm_var_rankVariable_value != "Choose an option" and cc_atm_var_accountId_value != "Choose an option":

#       cc_atm_var_historyPlot_plot = history_plot(atm_df, 'date', cc_atm_var_rankVariable_value, cc_atm_var_accountId_value)
#       cc_atm_var_historyPlot_plot

#   else:
      
#       st.write('Select options and submit')







# class Anomaly_size_prioritization:
#   def __init__(self, df):
#       self.df = df
#       self.anom_prioritization_df = self.data_frame()

#   def data_frame(self):
#       df = self.df

#      # sum_ATM
#       anom_sumPrioritization_instance = AnomalyRanker(hit_df = df, date_value = 'date', variable = 'sum_ATM')
#       anom_sumPrioritization_df = anom_sumPrioritization_instance.run()
#       anom_sumPrioritization_df = anom_sumPrioritization_df[['account_id',
#                                                              'month_id',
#                                                               'date',
#                                                               'anomaly',
#                                                               'anomaly_rank']]
#       anom_sumPrioritization_df.rename(columns = {'anomaly':'sum_ATM_anomaly',
#                                                   'anomaly_rank':'sum_ATM_anomaly_score'},
#                                                   inplace = True)

#       # count_ATM
#       anom_countPrioritization_instance = AnomalyRanker(hit_df = df, date_value = 'date', variable = 'count_ATM')
#       anom_countPrioritization_df = anom_countPrioritization_instance.run()
#       anom_countPrioritization_df = anom_countPrioritization_df[['account_id',
#                                                                  'month_id',
#                                                                  'date',
#                                                                  'anomaly',
#                                                                  'anomaly_rank']]
#       anom_countPrioritization_df.rename(columns = {'anomaly':'count_ATM_anomaly',
#                                                     'anomaly_rank':'count_ATM_anomaly_score'},
#                                                      inplace = True)

#       # merge both dfs
#       anom_prioritization_df = pd.merge(anom_sumPrioritization_df, 
#                                         anom_countPrioritization_df,
#                                         on = ['account_id','month_id','date'],
#                                         how = 'outer')
#       anom_prioritization_df = anom_prioritization_df.loc[(anom_prioritization_df['sum_ATM_anomaly'] == 1) | (anom_prioritization_df['count_ATM_anomaly'] == 1), :]
#       anom_prioritization_df.reset_index(drop = True, inplace = True)

#       st.dataframe(anom_prioritization_df)

#       return anom_prioritization_df

#   def plot(self):
#     anom_prioritization_df = self.anom_prioritization_df

#     """Plot of certain customer shows distribution of selected variable."""
#     with st.form("cc_anom_var_form_title"):
      
#       # Create dropdown list
#       self.anom_rankVariable_value = st.selectbox("Select an option:", ("Choose an option","sum_ATM_anomaly_score", "count_ATM_anomaly_score"))

#       # Create a number input field
#       self.anom_accountId_list = sorted(anom_prioritization_df['account_id'].unique())
#       self.anom_accountId_list.insert(0,'Choose an option')
#       self.anom_accountId_value = st.selectbox("Select an option:", self.anom_accountId_list)

#       # Freeze the program until the "Submit" button is clicked and a valid option is selected
#       self.anom_submitButton_component = st.form_submit_button("Submit")

#       # Perform computations and display the result when the "Submit" button is clicked
#       if self.anom_submitButton_component and self.anom_rankVariable_value != "Choose an option" and self.anom_accountId_value != "Choose an option":

#           self.anom_anomalyPlot_plot = anomaly_plot(hit_df = anom_prioritization_df, 
#                                                     variable = self.anom_rankVariable_value, 
#                                                     date_value = 'date', 
#                                                     id = self.anom_accountId_value)
        
#           st.plotly_chart(self.anom_anomalyPlot_plot)
#       else:
          
#           st.write('Select options and submit')

# cc_atm_anomalySizePrioritization_instance = Anomaly_size_prioritization(atm_df)
# cc_atm_anomalySizePrioritization_instance.plot()





# # sum_ATM
# cc_atm_anom_sumPrioritization_instance = AnomalyRanker(hit_df = atm_df, date_value = 'date', variable = 'sum_ATM')
# cc_atm_anom_sumPrioritization_df = cc_atm_anom_sumPrioritization_instance.run()
# cc_atm_anom_sumPrioritization_df = cc_atm_anom_sumPrioritization_df[['account_id',
#                                                                     'month_id',
#                                                                     'date',
#                                                                     'anomaly',
#                                                                     'anomaly_rank']]
# cc_atm_anom_sumPrioritization_df.rename(columns = {'anomaly':'sum_ATM_anomaly',
#                                                    'anomaly_rank':'sum_ATM_anomaly_score'},
#                                         inplace = True)

# # count_ATM
# cc_atm_anom_countPrioritization_instance = AnomalyRanker(hit_df = atm_df, date_value = 'date', variable = 'count_ATM')
# cc_atm_anom_countPrioritization_df = cc_atm_anom_countPrioritization_instance.run()
# cc_atm_anom_countPrioritization_df = cc_atm_anom_countPrioritization_df[['account_id',
#                                                                         'month_id',
#                                                                         'date',
#                                                                         'anomaly',
#                                                                         'anomaly_rank']]
# cc_atm_anom_countPrioritization_df.rename(columns = {'anomaly':'count_ATM_anomaly',
#                                                     'anomaly_rank':'count_ATM_anomaly_score'},
#                                           inplace = True)

# # merge both dfs
# cc_atm_anom_prioritization_df = pd.merge(cc_atm_anom_sumPrioritization_df, 
#                                          cc_atm_anom_countPrioritization_df,
#                                          on = ['account_id','month_id','date'],
#                                          how = 'outer')
# cc_atm_anom_prioritization_df = cc_atm_anom_prioritization_df.loc[(cc_atm_anom_prioritization_df['sum_ATM_anomaly'] == 1) | (cc_atm_anom_prioritization_df['count_ATM_anomaly'] == 1), :]
# cc_atm_anom_prioritization_df.reset_index(drop = True, inplace = True)
# cc_atm_anom_prioritization_df




# """Plot of certain customer shows distribution of selected variable."""
# with st.form("cc_anom_var_form_title2"):
   
#   # Create dropdown list
#   cc_atm_anom_rankVariable_value = st.selectbox("Select an option:", ("Choose an option","sum_ATM", "count_ATM"))

#   # Create a number input field
#   cc_atm_anom_accountId_list = sorted(cc_atm_anom_prioritization_df['account_id'].unique())
#   cc_atm_anom_accountId_list.insert(0,'Choose an option')
#   cc_atm_anom_accountId_value = st.selectbox("Select an option:", cc_atm_anom_accountId_list)

#   # Freeze the program until the "Submit" button is clicked and a valid option is selected
#   cc_atm_anom_submitButton_component = st.form_submit_button("Submit")

#   # Perform computations and display the result when the "Submit" button is clicked
#   if cc_atm_anom_submitButton_component and cc_atm_anom_rankVariable_value != "Choose an option" and cc_atm_anom_accountId_value != "Choose an option":

#       cc_atm_anom_anomalyPlot_plot = anomaly_plot(hit_df = atm_df, 
#                                                   variable = cc_atm_anom_rankVariable_value, 
#                                                   date_value = 'date', 
#                                                   id = cc_atm_anom_accountId_value)
    
#       cc_atm_anom_anomalyPlot_plot

#   else:
      
#       st.write('Select options and submit')






# with st.form("cc_atm_anom_form_title"):

#   # Create dropdown list
#   cc_atm_anom_rankVariable_value = st.selectbox("Select an option:", ("Choose an option","sum_ATM", "count_ATM"))

#   # Freeze the program until the "Submit" button is clicked and a valid option is selected
#   cc_atm_anom_submitButton_component_1 = st.form_submit_button("Submit_variable")

#   # Create a number input field
#   # account_id_list = sorted(atm_anomalies_rank_df['account_id'].unique())
#   # account_id_list.insert(0,'Choose an option')
#   # credit_cards_anomaly_account_id = st.selectbox("Select an option:", account_id_list)

#   # Perform computations and display the result when the "Submit" button is clicked
#   if cc_atm_anom_submitButton_component_1 and cc_atm_anom_rankVariable_value != "Choose an option":

#     cc_atm_anom_prioritization_instance = AnomalyRanker(hit_df = atm_df, date_value = 'date', variable = cc_atm_anom_rankVariable_value)
#     cc_atm_anom_prioritization_df = cc_atm_anom_prioritization_instance.run()
#     cc_atm_anom_prioritization_df

#   else:
     
#      st.write('Select option and submit')


#   # Create a number input field
#   cc_atm_anom_accountId_list = sorted(cc_atm_anom_prioritization_df['account_id'].unique())
#   cc_atm_anom_accountId_list.insert(0,'Choose an option')
#   cc_atm_anom_accountId_value = st.selectbox("Select an option:", cc_atm_anom_accountId_list)

#   cc_atm_anom_submitButton_component_2 = st.form_submit_button("Submit_accountId")

#   # Perform computations and display the result when the "Submit" button is clicked
#   if cc_atm_anom_submitButton_component_2 and cc_atm_anom_accountId_value != "Choose an option" and cc_atm_anom_accountId_value != "Choose an option":

#     cc_atm_anom_anomalyPlot_plot = anomaly_plot(hit_df = atm_df, 
#                                                 variable = cc_atm_anom_rankVariable_value, 
#                                                 date_value = 'date', 
#                                                 id = cc_atm_anom_accountId_value)
    
#     cc_atm_anom_anomalyPlot_plot

#   else:
     
#      st.write('Select option and submit')

#atm_sum_anomalies_rank_df.to_csv('atm_sum_anomalies_rank_df',header = True, index = False)




"""### Variable Size Prioritization

# #### sum_newRec
# """

# sum_newRec_prioritization_df = prioritization_df(newRec_df, 'sum_newRec')
# sum_newRec_prioritization_df

# # sum_newRec_prioritization_df.to_csv('sum_newRec_prioritization_df',header = True, index = False)

# sum_newRec_history_plot = history_plot(newRec_df, 'date', 'sum_newRec', 8261)
# sum_newRec_history_plot

# """#### count_newRec"""

# count_newRec_prioritization_df = prioritization_df(newRec_df, 'count_newRec')
# count_newRec_prioritization_df

# count_newRec_prioritization_df.to_csv('count_newRec_prioritization_df',header = True, index = False)

# count_newRec_history_plot = history_plot(newRec_df, 'date', 'count_newRec', 8261)
# count_newRec_history_plot

# """### Anomaly Size Prioritization

# #### sum_newRec
# """

# newRec_sum_anomaly_ranker = AnomalyRanker(hit_df = newRec_df, variable = 'sum_newRec', date_value = 'date',)
# newRec_sum_anomalies_rank_df = newRec_sum_anomaly_ranker.run()

# newRec_sum_anomalies_rank_df

# newRec_df[newRec_df['account_id'] == 8261]

# sum_newRec_anomaly_plot = anomaly_plot(newRec_df, 'sum_newRec', id = 1, date_value = 'date')

# sum_newRec_anomaly_plot

# """##### UAT"""

# newRec_df[newRec_df['account_id'] == 1]

# """#### count_newRec"""

# newRec_df

# newRec_count_anomaly_ranker = AnomalyRanker(newRec_df, 'count_newRec', date_value = 'date')
# newRec_count_anomalies_rank_df = newRec_count_anomaly_ranker.run()

# newRec_count_anomaly_plot = anomaly_plot(hit_df = newRec_df, variable = 'count_newRec', id = 63, date_value = 'date')

# newRec_count_anomaly_plot

# """##### UAT"""

# newRec_df[newRec_df['account_id'] == 98]










"""### Anomaly Prioritization

# #### Anomalys Size Prioritization Function (time_window_id)

# For money mule anomalies are detected only for customers that have at least 2 sameInOut and at least 3 transactions in total within analyzed period
# """

# import numpy as np
# from scipy.stats import norm

# def detect_anomalies(data, threshold=0.05):
#     """
#     Detect anomalies in a dataset using the Gaussian distribution.

#     Parameters:
#     data (numpy array): A 1D array of data.
#     threshold (float): A threshold value between 0 and 1. Data points with a probability
#         lower than this threshold are considered anomalies. Default is 0.05.

#     Returns:
#     numpy array: A 1D boolean array with the same length as data. True indicates an anomaly.
#     """
#     # Calculate mean and standard deviation of the data
#     mu, std = norm.fit(data)

#     # Calculate the probability density of each data point
#     pdf = norm.pdf(data, loc=mu, scale=std)

#     # Calculate the threshold value based on the given threshold
#     thres_val = norm.ppf(threshold, loc=mu, scale=std)

#     # Identify anomalies by comparing probability density to the threshold value
#     anomalies = pdf < thres_val

#     return anomalies

# sameInOut_df

# sameInOut_df[sameInOut_df['account_id']==5]

# import numpy as np
# from scipy.stats import norm

# threshold = 0.05
# data = sameInOut_df.loc[sameInOut_df['account_id'] == 1, 'sum_debits']

#  # Calculate mean and standard deviation of the data
# mu, std = norm.fit(data)

# # Calculate the probability density of each data point
# pdf = norm.pdf(data, loc=mu, scale=std)

# # Calculate the threshold value based on the given threshold
# thres_val = norm.ppf(threshold, loc=mu, scale=std)

# # Identify anomalies by comparing probability density to the threshold value
# anomalies = pdf < thres_val

# anomalies

# np.unique(anomalies)

# # from prophet import Prophet
# # from datetime import datetime
# # import plotly.express as px

# # class AnomalyRanker_money_mule:
# #   """
# #   The AnomalyRanker() class is designed to find and rank anomalies in time series data for each account in a given dataframe.
# #   It utilizes the Prophet forecasting model to generate predicted values and confidence intervals for each data point,
# #   and compares those values to the actual data to identify anomalies. The class returns a dataframe containing the
# #   identified anomalies, ranked by the difference between the predicted and actual values.
# #   """
# #   def __init__(self, df, hit_df, variable):
# #       # from master df take only hit account_id's
# #         temp_df = hit_df[hit_df['count_sameInOut'] > 1]

# #         temp_df = temp_df.groupby(['account_id','month_id']).agg({'sum_credits':'sum',
# #                                                                  'sum_debits':'sum',
# #                                                                  'count_sameInOut':'sum'}).reset_index()

# #         self.df = pd.merge(df.loc[df['account_id'].isin(temp_df['account_id'].unique())].sort_values(by = 'account_id').reset_index(drop = True),
# #                            temp_df[['account_id','month_id','{}'.format(variable)]],
# #                            how = 'right',
# #                            on = ['account_id','month_id'])

# #         self.variable = variable
# #         self.anomalies_rank_df = pd.DataFrame(columns=['account_id','month_id','date',f'{variable}','yhat_lower','yhat_upper','yhat','yreal','anomaly'])

# #   def run(self):
# #         account_ids = list(self.df['account_id'].unique())
# #         account_ids.sort()

# #         for i in account_ids:
# #             temp_df = self.df[self.df['account_id'] == i].loc[:, ['account_id','month_id','date',f'{self.variable}']]

# #             if temp_df.shape[0] > 2:
# #                 prophet_df = temp_df.loc[:, ['date',f'{self.variable}']]
# #                 prophet_df.rename(columns={'date':'ds', f'{self.variable}':'y'}, inplace=True)

# #                 model = Prophet(daily_seasonality=False, yearly_seasonality=False, weekly_seasonality=False,
# #                                 interval_width=0.95, changepoint_range=0.8)
# #                 model.fit(prophet_df)

# #                 forecast = model.predict(prophet_df)
# #                 forecast['yreal'] = prophet_df['y'].tolist()
# #                 forecast['anomaly'] = 0
# #                 forecast.loc[forecast['yreal'] > forecast['yhat_upper'], 'anomaly'] = 1
# #                 forecast.loc[forecast['yreal'] < forecast['yhat_lower'], 'anomaly'] = 1

# #                 temp_df[['yhat_lower', 'yhat_upper', 'yhat', 'yreal', 'anomaly']] = forecast[['yhat_lower', 'yhat_upper', 'yhat', 'yreal', 'anomaly']].values
# #                 temp_df = temp_df[temp_df['anomaly']==1].reset_index(drop=True)

# #                 self.anomalies_rank_df = self.anomalies_rank_df.append(temp_df)

# #         self.anomalies_rank_df['anomaly_rank'] = self.anomalies_rank_df.loc[:, ['yhat', 'yreal']].apply(lambda x: round(abs(x[0]-x[1]), 5), axis=1)
# #         # self.anomalies_rank_df = self.anomalies_rank_df[self.anomalies_rank_df['yreal'] > self.anomalies_rank_df['yhat']]

# #         self.anomalies_rank_df = self.anomalies_rank_df.groupby(['account_id', 'month_id', 'date','anomaly','yreal']).agg({'anomaly_rank':'max'}).reset_index()
# #         self.anomalies_rank_df = self.anomalies_rank_df.rename(columns = {'yreal':'amount'})

# #         self.anomalies_rank_df.sort_values(by='anomaly_rank', ascending=False, inplace=True)
# #         self.anomalies_rank_df.reset_index(drop=True, inplace=True)

# #         return self.anomalies_rank_df

# # def anomaly_plot_money_mule(hit_df, variable, id):

# #   """
# #   The anomaly_plot function takes a Pandas dataframe df and two strings variable and id.
# #   It creates a Prophet model using the Prophet class from the fbprophet library with
# #   specific settings for daily, yearly, and weekly seasonality, and a changepoint range of 0.8.
# #   The function then generates a forecast for the variable column of the df dataframe
# #   for the specified id using the fitted model. The function then marks any anomalies detected
# #   in the forecast by checking if the actual values yreal fall outside the predicted range yhat_lower and yhat_upper.
# #   Finally, the function generates a scatter plot using the plotly library, with actual yreal values on the y-axis,
# #   forecasted ds values on the x-axis, and anomalies marked in blue. The title and formatting of the plot are also
# #    customized using the plotly functions. The function returns the plot.
# #   """

# #   temp_df = hit_df[hit_df['account_id'] == id]

# #   # hit_df = hit_df[hit_df['account_id'] == id]

# #   # hit_df_ = hit_df_.groupby(['account_id','month_id']).agg({'{}'.format(variable) : 'sum'}).reset_index()

# #   # temp_df = pd.merge(df,
# #   #                    hit_df_,
# #   #                    on = ['account_id', 'month_id'],
# #   #                    how = 'right')

# #   prophet_df= temp_df.loc[:,['window_start_date','{}'.format(variable)]].rename(columns = {'window_start_date':'ds', '{}'.format(variable):'y'})

# #   model = Prophet(daily_seasonality=False, yearly_seasonality=False, weekly_seasonality=False,
# #                   interval_width=0.95, changepoint_range=0.8).fit(prophet_df)

# #   forecast = model.predict(prophet_df)
# #   forecast['yreal'] = prophet_df['y'].tolist()
# #   forecast['anomaly'] = ((forecast['yreal'] > forecast['yhat_upper']) | (forecast['yreal'] < forecast['yhat_lower'])).astype(int)

# #   plot = px.scatter(forecast,
# #                     x='ds',
# #                     y='yreal',
# #                     color='anomaly',
# #                     color_continuous_scale='Bluyl',
# #                     title='Detekcja anomalii zmiennej {} dla klienta {}'.format(variable,id),
# #                     template='plotly_dark',
# #                     width=950,
# #                     height=500,
# #                     labels={
# #                             "ds": "date",
# #                             "yreal": "{}".format(variable)
# #                             })
# #   plot.update_traces(textposition="bottom right")

# #   return plot

# """#### sum_sameInOut"""

# # sameInOut_df

# # sameInOut_sum_anomaly_ranker = AnomalyRanker(sameInOut_df, variable = 'sum_debits', date_value = 'window_start_date')
# # sameInOut_sum_anomalies_rank_df = sameInOut_sum_anomaly_ranker.run()

# # sameInOut_sum_anomalies_rank_df

# # sum_sameInOut_anomaly_plot = anomaly_plot_money_mule(hit_df = sameInOut_df,
# #                                           variable = 'sum_debits',
# #                                           # date_value = 'window_start_date',
# #                                           id = 67)

# # sum_sameInOut_anomaly_plot

# """##### UAT"""

# # sameInOut_df[sameInOut_df['account_id']==67]

# """#### count_sameInOut"""

# # sameInOut_count_anomaly_ranker = AnomalyRanker_money_mule(df, sameInOut_df, 'count_sameInOut')
# # sameInOut_count_anomalies_rank_df = sameInOut_count_anomaly_ranker.run()

# # sameInOut_count_anomalies_rank_df

# # sameInOut_count_anomaly_plot = anomaly_plot_money_mule(df, sameInOut_df, 'count_sameInOut', sameInOut_count_anomalies_rank_df.loc[0,'account_id'])

# # sameInOut_count_anomaly_plot

# """# Archive

# * meanATM = mean sumy wypłat z bankomatu w miesiącu x(t) vs. mean sumy wypłat z bankomatu w miesiącach od x(0) do x(t-1)
#   - FRAUD kradzieży karty, kradzieży konta, tożsamości
#   https://www.cashless.pl/9359-jakie-sa-najpopularniejsze-metody-oszustow-internetowych.
# * stdCash = mean sumy wszystkich transakcji credit w miesiącu vs. mean sumy wszystkich transakcji credit w poprzednich miesiacach
#   - FRAUD wypłacania wiekszej ilości pieniędzy, kradzież hasła i tym samym dostępu do konta. nagle zwiekszona suma wyplat swiadczy o fraudzie

# * stdRecip = ilość nowych odbiorców
#  - FRAUD Authorized Push Payment Fraud

# * sumTurn = (suma wartości wszystkich transakcji w miesiącu x(t)) / (suma wartości wszystkich transakcji w miesiącach od x(0) do x(t-1))
#  -

# * countRound = ilość okrągłych transferów przychodzących i wychodzących w miesiącu x(t) poniżej 10000 euro każdy

# * countSame = ilość par transakcji w miesiącu x(t) gdzie para składa się z jednej transakcji przychodzącej i jednej transakcji wychodzącej oraz obie transakcje są równe.
#   -  FRAUD Money Mule
#   https://feedzai.com/blog/7-types-of-instant-transfers-fraud-you-should-worry/


# * czas transakcji - wiekszosc platnosci jest raczej w dzien, wieczorem. oszusci sciagaja z kart kase w nocy.
#   - FRAUD sciaganie z kart nieautoryzowanych platnosci

# # Testy

# 1. funkcja anomalii wyrzuci błąd jeżeli nie znajdzie żadnej anomalii - do naprawy
# """








# def prioritization_df_money_mule(df, value):
#   """
#   Returns dataframe sorted descending by declared value.
#   """
#   prioritization_df = df.sort_values(by = '{}'.format(value), ascending = False)
#   prioritization_df.reset_index(drop = True, inplace = True)
#   return prioritization_df

# import plotly.express as px

# def history_plot_money_mule(hit_df, x_value, y_value, client_id):
#   """
#   Returns time series for given df and given value for given client_id
#   """

#   temp_df = hit_df[hit_df['account_id']==client_id]
#   plot = px.scatter(temp_df,
#                  x='{}'.format(x_value),
#                  y='{}'.format(y_value),
#                  width=950,
#                  title='Amount of {} per {} for client {}'.format(y_value, x_value, client_id),
#                  template='plotly_dark')

#   plot.update_traces(textposition="bottom right")

#   return plot

# """#### sum_sameInOut"""

# sum_sameInOut_prioritization_df = prioritization_df(sameInOut_df, 'sum_debits')
# sum_sameInOut_prioritization_df

# # sum_sameInOut_prioritization_df.to_csv('sum_sameInOut_prioritization_df',header = True, index = False)

# sum_sameInOut_history_plot = history_plot(sameInOut_df, 'window_start_date', 'sum_debits', 58)
# sum_sameInOut_history_plot

# """#### count_sameInOut"""

# count_sameInOut_prioritization_df = prioritization_df(sameInOut_df, 'count_sameInOut')
# count_sameInOut_prioritization_df

# # count_sameInOut_prioritization_df.to_csv('count_sameInOut_prioritization_df',header = True, index = False)

# count_sameInOut_history_plot = history_plot(sameInOut_df, 'window_start_date','count_sameInOut', 100)
# count_sameInOut_history_plot