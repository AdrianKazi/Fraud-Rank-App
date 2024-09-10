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

#################### HEURISTICS

# CREDIT CARDS THEFT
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

# AUTHORIZED PUSH PAYMENTS
class APP:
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
            trans_sum += temp_df.loc[(temp_df.loc[:,'account_id'] == fil_account_id) &
                                     (temp_df.loc[:,'month_id'] == fil_month_id) &
                                     (temp_df.loc[:,'recipient_account'] == rec_acc), 'amount'].reset_index(drop = True).sum()

          return trans_sum


        # Adding count_newRec column

        def count_newRec(self):
          grouped_df = self.grouped_df
          df = self.df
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

# MONEY MULE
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
            df = self.df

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
            final_df.fillna(0, inplace = True)
            self.final_df = final_df

            return self.final_df
        
def date_range(df):
    # convert the 'date' column to datetime format, and find the minimum and maximum dates
    df['date'] = pd.to_datetime(df['date'])
    max_date = df['date'].max()
    min_date = df['date'].min()

    # create a date range between the minimum and maximum dates, with a frequency of one day
    date_range = pd.date_range(start=min_date, end=max_date, freq='D')

    # return the date range
    return date_range

def windows(df, time_window, date_range):
    # get the time window and date range from the class instance
    time_window = time_window
    date_range = date_range

    # initialize a time window ID and a dictionary to store the window start and end dates
    time_window_id = 0
    window_dict = {}

    # sort the DataFrame by account ID
    df = df.sort_values(by='account_id')

    # create an empty DataFrame to store the same in/out data for each window
    sameInOut_df = pd.DataFrame(columns=['account_id', 'time_window_id', 'window_start_date', 'widnow_end_date', 'sum_sameInOut', 'count_sameInOut'])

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
    window_df = pd.DataFrame(data)

    # return the window DataFrame
    return window_df

class MM:
    def __init__(self, trans_df, mm_df, time_window, contamination = 0.05):
      self.trans_df = trans_df
      self.mm_df = mm_df
      self.time_window = time_window
      # self.variable = variable
      self.contamination = contamination

      self.hit_account_ids = mm_df['account_id'].unique()

      self.filtered_trans_df = self.filtered_trans_df()
      self.plot_mm_df = self.plot_mm_df()

    def filtered_trans_df(self):
      mm_df = self.mm_df
      trans_df = self.trans_df
      hit_account_ids = self.hit_account_ids
      time_window = self.time_window


      # get all account_ids from mm_df
      self.account_id_list = mm_df['account_id'].unique()

      # filtered_trans_df includes all transactions of all hit account_ids in mm_df. As a reminder mm_df includes only hits. For plot we need hits and non hits, that why we create filtered_trans_df to include all transactions hit and non-hit
      # hit_account_ids = mm_df['account_id'].unique()
      filtered_trans_df = trans_df[trans_df['account_id'].isin(hit_account_ids)]
      filtered_trans_df.reset_index(drop = True, inplace = True)

      # Create time windows df so we will be able to merge time_window_id with filtered_trans_df. We need time_window_id to provide plot. Plot in money mule will be based on time_window_id thats why we need it.
      windows_ids_df = windows(trans_df, time_window = time_window, date_range = date_range(trans_df))

      # Assuming 'date' column is in datetime format in filtered_trans_df
      filtered_trans_df['date'] = pd.to_datetime(filtered_trans_df['date'])

      # Apply lambda function to each row in filtered_trans_df
      filtered_trans_df['time_window_id'] = filtered_trans_df.apply(
          lambda row: (
              windows_ids_df.loc[
                  (windows_ids_df['window_start_date'] <= row['date']) &
                  (row['date'] <= windows_ids_df['window_end_date']),
                  'time_window_id'
              ].iloc[0]
              if not windows_ids_df.loc[
                  (windows_ids_df['window_start_date'] <= row['date']) &
                  (row['date'] <= windows_ids_df['window_end_date']),
                  'time_window_id'
              ].empty
              else pd.NaT
          ),
          axis=1)

      return filtered_trans_df

    def plot_mm_df(self):
      mm_df = self.mm_df
      filtered_trans_df = self.filtered_trans_df
      # we need to merge mm_df which is heuristic df and filtered_trans_df so we will have variables like sum_credit_sameInOut, sum_debits_sameInOut and count_sameInOut from mm_df and columns like time_window_id from filtered_trans_df in one table

      plot_mm_df = pd.merge(mm_df, filtered_trans_df, how = 'right', on = ['account_id', 'month_id', 'time_window_id']).fillna(0)
      plot_mm_df.drop(['trans_id','date'], axis = 1, inplace = True)
      plot_mm_df = plot_mm_df.groupby(['account_id','month_id','time_window_id']).agg({'window_start_date':'first',
                                                                                        'window_end_date':'last',
                                                                                        'sum_credits_sameInOut':'sum',
                                                                                        'sum_debits_sameInOut':'sum',
                                                                                        'count_sameInOut':'sum',
                                                                                        'hit':'max',
                                                                                        'amount':'sum',
                                                                                        'type':'first',
                                                                                        'operation':'first',
                                                                                        'recipient_account':'sum'}).reset_index()

      return plot_mm_df

    def anomaly_df(self):
        account_id_list = self.hit_account_ids
        plot_mm_df = self.plot_mm_df
        # variable = self.variable
        contamination = self.contamination

        anomaly_df = pd.DataFrame(columns = ['account_id',
                                             'time_window_id',
                                             'sum_credits_sameInOut', 'sum_credits_sameInOut_anomaly','sum_credits_sameInOut_anomaly_score',
                                             'sum_debits_sameInOut', 'sum_debits_sameInOut_anomaly','sum_debits_sameInOut_anomaly_score',
                                             'count_sameInOut', 'count_sameInOut_anomaly','count_sameInOut_anomaly_score'])


        for account_id in account_id_list:
            # Każdy klient ma nieciągłe time_window_id ma transackcje np. w time_window_id 1, 5, 10. Aby dobrze zmierzyć anomalie musimy wziąć pod uwagę też time_window_id w których nie było transakcji czyli w tym przypadku 1,2,3,4,5,6,7,8,9,10 i wszystkie time_window_id oprocz 1,5, 10 w ktorych byly hity beda miały 0 ale beda brane pod uwage przy detekcji anomalii . tutaj dodajemy te brakujące time_window_id

            variable_anomaly_dfs_dict = {}

            for variable in ['sum_credits_sameInOut','sum_debits_sameInOut','count_sameInOut']:
                single_customer_variable_df = plot_mm_df[plot_mm_df['account_id'] == account_id][['account_id','time_window_id',f'{variable}']]

                # # Adding full range of dates between start and end date
                start = single_customer_variable_df['time_window_id'].min()
                end = single_customer_variable_df['time_window_id'].max()
                idx = pd.DataFrame(list(range(start, end + 1)), columns = ['time_window_id'])

                # forecast = pd.merge(customers_variable_df, idx, how = 'right', on = 'time_window_id')
                single_customer_variable_df = pd.merge(single_customer_variable_df, idx, how = 'right', on = 'time_window_id').fillna(0).sort_values(by = 'time_window_id')

                # Select the feature for anomaly detection
                X = single_customer_variable_df[[f'{variable}']]

                # Create an Isolation Forest model
                clf = IsolationForest(contamination=contamination)  # You can adjust the contamination parameter

                # Fit the model and predict anomalies
                single_customer_variable_df[f'{variable}_anomaly'] = clf.fit_predict(X)

                # Add anomaly scores to the dataframe
                single_customer_variable_df[f'{variable}_anomaly_score'] = clf.score_samples(X)

                # Multiply anomaly score by -1. Anomaly score is always negative, the lower number the higher likelihood of anomaly. We need to change it so it will be more intuitive for user to sort.
                single_customer_variable_df[f'{variable}_anomaly_score'] = np.round(single_customer_variable_df[f'{variable}_anomaly_score']*100,2) * -1

                # Normalize score_alerts from 0 to 1
                # scaler = MinMaxScaler()
                # scaler.fit(single_customer_variable_df[[f'{variable}_anomaly_score']])
                # single_customer_variable_df[f'{variable}_anomaly_score'] = scaler.transform(single_customer_variable_df[[f'{variable}_anomaly_score']])

                # Convert predictions to 1 for anomalies and 0 for normal data points
                single_customer_variable_df[f'{variable}_anomaly'] = np.where(single_customer_variable_df[f'{variable}_anomaly'] == -1, 1, 0)

                # Add variable_df to variable_anomaly_dfs_dict
                variable_anomaly_dfs_dict[f'{variable}'] = single_customer_variable_df


            # Define the columns on which to perform the join
            on_columns = ['account_id','time_window_id']

            # Perform the join using pd.merge
            joined_df = pd.merge(variable_anomaly_dfs_dict['sum_debits_sameInOut'], variable_anomaly_dfs_dict['sum_credits_sameInOut'], on=on_columns, how='outer')
            joined_df = pd.merge(joined_df, variable_anomaly_dfs_dict['count_sameInOut'], on=on_columns, how='outer')

            # Take only anomaly hits
            joined_df = joined_df[(joined_df['sum_debits_sameInOut_anomaly'] == 1) | (joined_df['sum_credits_sameInOut_anomaly'] == 1) | (joined_df['count_sameInOut_anomaly'] == 1)]

            # add concatenated_df do anomaly_df
            anomaly_df = pd.concat([anomaly_df, joined_df], ignore_index=True)

        anomaly_df = anomaly_df.sort_values(by = 'account_id').reset_index(drop = True)

        return anomaly_df

    def plot(self, account_id, variable):
        plot_mm_df = self.plot_mm_df
        contamination = self.contamination

        single_customer_variable_df = plot_mm_df[plot_mm_df['account_id'] == account_id][['time_window_id',f'{variable}']]

        # Każdy klient ma nieciągłe time_window_id ma transackcje np. w time_window_id 1, 5, 10. Aby dobrze zmierzyć anomalie musimy wziąć pod uwagę też time_window_id w których nie było transakcji czyli w tym przypadku 1,2,3,4,5,6,7,8,9,10 i wszystkie time_window_id oprocz 1,5, 10 w ktorych byly hity beda miały 0 ale beda brane pod uwage przy detekcji anomalii . tutaj dodajemy te brakujące time_window_id
        # # Adding full range of dates between start and end date
        start = single_customer_variable_df['time_window_id'].min()
        end = single_customer_variable_df['time_window_id'].max()
        idx = pd.DataFrame(list(range(start, end + 1)), columns = ['time_window_id'])

        # forecast = pd.merge(customers_variable_df, idx, how = 'right', on = 'time_window_id')
        single_customer_variable_df = pd.merge(single_customer_variable_df, idx, how = 'right', on = 'time_window_id').fillna(0).sort_values(by = 'time_window_id')

        # Select the feature for anomaly detection
        X = single_customer_variable_df[[f'{variable}']]

        # Create an Isolation Forest model
        clf = IsolationForest(contamination=contamination)  # You can adjust the contamination parameter

        # Fit the model and predict anomalies
        single_customer_variable_df['anomaly'] = clf.fit_predict(X)

        # Add anomaly scores to the dataframe
        single_customer_variable_df['anomaly_score'] = clf.score_samples(X)

        # Convert predictions to 1 for anomalies and 0 for normal data points
        single_customer_variable_df['anomaly'] = np.where(single_customer_variable_df['anomaly'] == -1, 1, 0)

        x = 'time_window_id_' + single_customer_variable_df['time_window_id'].astype(str)
        #  + '_month_id_' + customers_variable_df['month_id'].astype(str)

        plot = px.scatter(single_customer_variable_df,
                          x = x,
                          y = f'{variable}',
                          color = 'anomaly',
                          template='plotly_dark',
                          width=1300,
                          height=700,
                          labels={"x": "time interval",
                                    "yreal": "{}".format(variable)},
                          color_continuous_scale='Agsunset',
                          opacity = 0.7)
        # Update layout for responsiveness
        plot.update_layout(autosize=True,  # Set autosize to True for responsiveness
                           margin=dict(l=0, r=0, b=0, t=0))
        
        plot.update_traces(textposition="bottom right")
        # plot.show()

        st.plotly_chart(plot,use_container_width=True)
