# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import numpy as np
np.float_ = np.float64
from sklearn import preprocessing
from datetime import datetime
from prophet import Prophet
# from fbprophet import Prophet
from datetime import datetime
import plotly.express as px
from sklearn.preprocessing import MinMaxScaler

from data_transformations import encode_month_id, decode_month_id
from prioritization import heuristic_hit_across_all_months, anomalyRanker, anomaly_plot, prioritization_df, history_plot, Variable_size_prioritization, anomaly_df_s_sum, anomaly_df_d_sum, plot
from heuristics import ATM, APP, SameInOut, date_range, windows, MM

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

tab1, tab2, tab3, tab4 = st.tabs(["What Is Fraud Rank?", "Input Data", "Fraud Detection", "Authors"])

with tab1:
  st.markdown("# Fraud Rank App")

  st.markdown("""<p style="text-align: justify;">Fraud Rank is a custom model that identifies transactions that are suspicious and ranks them. The ranking is based on one of two features: the anomaly size (Anomaly Size Prioritization) or variable size (Variable Size Prioritization).""", unsafe_allow_html=True)

  st.markdown('### Anomaly Size Prioritization')

  st.markdown("""<p style="text-align: justify;">Let's say that one customer has 2 up to 4 ATM withdrawals each month. One month, he had 9 ATM withdrawals. That is an anomaly; the bigger the anomaly, the higher the rank.""", unsafe_allow_html=True)

  st.markdown("### Fraud Types")

  st.markdown("At the moment, Fraud Rank provides detection of 3 fraud types:")

  st.markdown("""
  * Credit Cards Credential Theft
  * Authorized Push Payments
  * Money Mule Fraud""")

  st.markdown("### Note")
  
  st.markdown("""<p style="text-align: justify;">Fraud Rank is not a tool for defining customers that are frauds or were victims of fraud activities, but it's a tool for prioritizing cases for AML agents' investigation and for banks trying to prevent fraud activity on the fly. Nowadays, we experience more and more transactions each month, which makes it impossible to verify all cases by humans. We're also convinced that humans are crucial for detecting frauds and can't be fully replaced by machines. However, machines are becoming more and more useful, making AML agents' and banks' work easier, more efficient, and faster.</p>""", unsafe_allow_html=True)

  trans_df = pd.read_csv('./Data/transactions_small.csv')

  encode_month_id(trans_df)

  decode_month_id(trans_df)

with tab2:
  st.markdown("# Input Data")

  st.markdown("""<p style="text-align: justify;">For the Fraud Rank App, exemplary data was used. The data comes from Berka Czech bank and consists of actual customer transaction data. Within the app, you can use this exemplary data. To use your own data, please contact the app owners.</p>""",unsafe_allow_html=True)

  data_button = st.button("Show Data")

  if data_button:
      st.dataframe(trans_df)

with tab3:
  st.markdown('# Fraud Detection')
  with st.expander("Credit Cards Credential Theft"):
    """## Credit Cards"""

    """### Heuristic"""
    st.markdown("""<p style="text-align: justify;">In Credit Card fraud, we're trying to find anomalies in ATM withdrawals. The assumption is that each customer has a similar ATM withdrawal count and sum throughout the month. For most people, it's usual to withdraw a similar amount a similar number of times over one month. That's why the Credit Card fraud detection function below tries to identify anomalies in both the count and sum of ATM withdrawals in monthly periods for each customer separately. A high anomaly in ATM withdrawals can indicate Credit Card credential theft since it doesn't fit the behavioral model of a certain client.""", unsafe_allow_html=True)

    """### Variables"""
    st.markdown("""<p style="text-align: justify;">The model takes each account_id and quantifies the distribution of a customer's ATM withdrawals in terms of count and sum over the month (atm_count and atm_sum). If a customer has atm_count = 5, that means in one month he withdrew cash 5 times from the ATM. For Anomaly Size Prioritization, the model looks for anomalies in either count or sum. For Variable Size Prioritization, it simply shows the plot of the sum or count of ATM withdrawals.""", unsafe_allow_html=True)
    
    atm_df = ATM(trans_df)

    """### Anomaly Size Prioritization"""
    info_button_anom('key_1')
    atm_run = st.button("Run Credit Cards Anomaly Prioritization")

    if atm_run != None:
      placeholder = st.empty()
      placeholder.markdown('Be patient...')

      cc_atm_anomaly_df = anomaly_df_s_sum(trans_df = trans_df, 
                                           hit_df = atm_df, 
                                           heuristic = 'ATM', 
                                           time_interval_column = 'date')
      placeholder.empty()
      st.dataframe(cc_atm_anomaly_df)
      st.markdown('Click columns to sort by anomaly_score, then select the desired account_id and variable to plot out the customer\'s given variable history.')


      plot(trans_df = trans_df, 
          hit_df = atm_df, 
          form_key = 'cc_atm_anomaly_plot', 
          time_interval_column='date',
          heuristic='ATM',
          anom_prioritization_df=cc_atm_anomaly_df, 
          debits_credits_split = False)

  with st.expander("Authorized Push Payments"):
      """## Authorized Push Payments """
      """### Heuristic"""
      st.markdown("""<p style="text-align: justify;">In this scam, the victim who is the bank's client thinks that he has sent money to a legitimate organization, e.g., the Police Department, while, in fact, money has been sent to a fraudster. The customer is here a victim and was most likely manipulated by fraudsters who impersonate someone. It's important here to find any potential anomalies in transactions sent to new recipients. An AML agent should take into account both the count and sum of transactions sent to never-seen-before recipients.""", unsafe_allow_html=True)

      """### Variables"""
      st.markdown("""<p style="text-align: justify;">We're using here 2 variables, newRec_count and newRec_sum, which are the count and sum of transactions sent to new recipients by one account_id within a period of one month.</p>""", unsafe_allow_html=True)
      
      """### Hyperparameters"""
      st.markdown("""<p style="text-align: justify;">Before you go, define how long familiarization should take, so the number of months in which recipients won't be counted as new ones. It's good practice to set familiarization months higher than 0; otherwise, all bank's customers in their first month will have newRec value the same as the value of all recipients of transactions in that month. Keep in mind that the higher value of familiarization months you set, the smaller the newRec value will be. Let's say that familiarization months are 3. That would mean all recipients of transactions from the first 3 months for all account_id's will be automatically marked as familiar and won't count as a new recipient (newRec) in the future.""", unsafe_allow_html=True)

      min_famMonths_value = 0
      max_famMonths_value = 6

      if 'authorized_push_payments_clicked' not in st.session_state:
        st.session_state.authorized_push_payments_clicked = False

      def move_slider():
        st.session_state.authorized_push_payments_clicked = False

      def click_button():
        st.session_state.authorized_push_payments_clicked = True

      selected_famMonths = st.slider("Select the familiarization months amount value", min_famMonths_value, max_famMonths_value, min_famMonths_value,on_change=move_slider)

      """### Anomaly Size Prioritization"""
      info_button_anom('key_2')
      st.button("Run APP Anomaly Prioritization",on_click=click_button)

      if st.session_state.authorized_push_payments_clicked:
        placeholder = st.empty()
        placeholder.markdown('Be patient...')

        app = APP(df = trans_df, familiarization_months = selected_famMonths)
        app_df = app.run()
        app_newRec_anomaly_df = anomaly_df_s_sum(trans_df = trans_df, 
                                                  hit_df = app_df, 
                                                  heuristic = 'newRec', 
                                                  time_interval_column = 'date')

        placeholder.empty()
        st.dataframe(app_newRec_anomaly_df)
        st.markdown('Click columns to sort by anomaly_score columns, then select desired account_id and variable to plot out customer\'s given variable history.')

        plot(trans_df = trans_df, 
             hit_df = app_df, 
             form_key = 'app_newRec_anomaly_plot', 
             time_interval_column='date',
              heuristic='newRec',
              anom_prioritization_df=app_newRec_anomaly_df, 
              debits_credits_split = False)

  with st.expander("Money Mule"):
      """## Money Mules"""

      """### Heuristic"""
      st.markdown("""<p style="text-align: justify;">In Money Mule fraud, we're looking for activity of a customer that shows he's a sort of intermediary in transactions. Thus, we've decided to look for pairs of transactions where one is incoming and the second one is outgoing, which at the same time are of the same amount or similar. If a customer receives $200 and within a short time transfers this $200 to another recipient, we count this as 1 pair. The more pairs, the more suspicious the behavior.""", unsafe_allow_html=True)

      """### Variables"""
      st.markdown("""<p style="text-align: justify;">In this heuristic, we use 2 variables: sameInOut_count and sameInOut_sum, which represent the count and sum of pairs of incoming and outgoing transactions for one account_id within a given scope of time and amount difference.""", unsafe_allow_html=True)


      """### Hyperparameters"""
      st.markdown("""<p style="text-align: justify;">Well, a similar amount or a short time of transfer is not too precise, is it? That's why you can adjust those two parameters in sliders below. Let's take a closer look at them.""", unsafe_allow_html=True)
                     
      st.markdown("""<p style="text-align: justify;">The time window value is just a window in which the customer needs to receive and then transfer money out to consider it as a hit. If a window value is 5, that means, for example, sameInOut will consider two transactions as a hit if one was incoming, the second one was outgoing, and both operations were made within a scope of 5 days. Be aware that making the window value shorter limits the range of hits, which may end up with no hits at all. In contrast, selecting too wide a window value can return hits for every customer. It's recommended to select a window value from 1 up to 5 days.""",unsafe_allow_html=True)

      st.markdown("""<p style="text-align: justify;">The amount window value is responsible for how incoming and outgoing transactions should be similar to be considered as a hit. If an amount window value is $100, that means a $900 incoming transaction and a $970 outgoing transaction will be considered as a hit, of course, if both operations were made within the scope given by the time window value.""", unsafe_allow_html=True)

      """### Note"""
      st.markdown("""<p style="text-align: justify;">Be aware that Money Mule fraud is a bit different from others. Other heuristics assume that the bank's client is a victim of fraud and is not a fraudster himself. Here, the owner of the account is treated as whether or not he is aware of being a part of a fraud. From a legal perspective, in both cases, the owner of the account is considered guilty. From a fraud detection perspective, we need to change our way of thinking. If the customer can actively participate in the fraud, that means he can control the flow of funds and make the bank unaware of fraudulent activity. That's why it is recommended here not to rely just on anomaly detection. The customer could simply set up a new account for fraudulent activity, transferring money to legal recipients, making the source harder to track and the money laundered. If so, we won't be able to see an anomaly because from the start, the bank's customer had a high sameInOut value. Here, we need to track high values of the sameInOut variable first.""", unsafe_allow_html=True)

      if 'money_mule_clicked' not in st.session_state:
        st.session_state.money_mule_clicked = False

      def move_slider():
        st.session_state.money_mule_clicked = False

      def click_button():
        st.session_state.money_mule_clicked = True

      min_day_value = 1
      max_day_value = 10

      selected_time_window = st.slider("Select a time window value", min_day_value, max_day_value, min_day_value,on_change=move_slider)

      min_amount_value = 0
      max_amount_value = 200

      selected_amount = st.slider("Select the amount window value", min_amount_value, max_amount_value, min_amount_value,on_change=move_slider)

      """### Anomaly Size Prioritization"""
      info_button_anom('key_3')
      st.button("Run Money Mule Anomaly Prioritization",on_click=click_button)

      if st.session_state.money_mule_clicked:

        placeholder = st.empty()
        placeholder.markdown('Be patient...')

        mm = SameInOut(trans_df, time_window = selected_time_window, amount_range = selected_amount)
        mm_df = mm.run()

        Anomaly_moneymule = MM(trans_df = trans_df, mm_df = mm_df, time_window = selected_time_window)

        mm_anomaly_df = Anomaly_moneymule.anomaly_df()

        placeholder.empty()
        st.dataframe(mm_anomaly_df)
        st.markdown('Click columns to sort by anomaly_score columns, then select desired account_id and variable to plot out customer\'s given variable history.')

        form_key = 'mm_sameInOut_anomaly_plot'

        with st.form(form_key):
          anom_rankVariable_value = st.selectbox("Variable:", ("Select variable","sum_debits_sameInOut", 'sum_credits_sameInOut',"count_sameInOut"))
          anom_accountId_list = sorted(mm_anomaly_df['account_id'].unique())
          anom_accountId_list.insert(0,'Select account_id')
          anom_accountId_value = st.selectbox("Account ID:", anom_accountId_list)

          mm_anom_submitButton = st.form_submit_button("Submit")

          if mm_anom_submitButton:
            mm_anomaly_plot = Anomaly_moneymule.plot(account_id = int(anom_accountId_value), variable = anom_rankVariable_value)

          else:
            st.write('Select options and submit')

with tab4:
  st.markdown('# Authors')
  def author_section(name, description, linkedin_url, github_url, email):
      # st.write(f"{name}")
      st.markdown(f'''
          <div style="display: flex; flex-direction: column; align-items: center; text-align: center;">
          <div>{name}</div>
          <div>{description}</div>
          <div style="display: flex; align-items: center; margin-top: 5px">
            <div>
                <div style="border-radius: 50%; overflow: hidden; margin: 0 30px; width: 30px; height: 30px;">
                    <img src="https://upload.wikimedia.org/wikipedia/commons/c/ca/LinkedIn_logo_initials.png" alt="LinkedIn" style="width: 100%; height: 100%;">
                </div>
                <a href="{linkedin_url}" target="_blank" style="text-decoration: none;">LinkedIn</a>
            </div>

            <div>
                <div style="border-radius: 50%; overflow: hidden; margin: 0 30px; width: 30px; height: 30px;">
                    <img src="https://github.githubassets.com/images/modules/logos_page/GitHub-Mark.png" alt="GitHub" style="width: 100%; height: 100%;">
                </div>
                <a href="{github_url}" target="_blank" style="text-decoration: none;">GitHub</a>
            </div>

            <div>
                <div style="border-radius: 50%; overflow: hidden; margin: 0 30px; width: 30px; height: 30px;">
                    <img src="https://www.gstatic.com/images/icons/material/product/2x/gmail_48dp.png" alt="Gmail" style="width: 100%; height: 100%;">
                </div>
                <a href="mailto:{email}" target="_blank" style="text-decoration: none;">Email</a>
            </div>
          </div>
          </div>
      ''', unsafe_allow_html=True)

  # Replace with actual URLs and emails
  author_section("Adrian S. Kazi", 
                "Data science, fraud heuristics, anomaly model design, data vizualisations, back-end and front-end adjustments.",
                "https://www.linkedin.com/in/adrian-s-k-29135a193/", 
                "https://github.com/AdrianSKazi", 
                "ad94kaz@gmail.com")
  st.divider()
  author_section("Patryk Kurek", 
                "Streamlit setup, backend and front-end adjustments.",
                "https://www.linkedin.com/in/patryk-kurek-5150491b3/",
                "https://github.com/Patryk404", 
                "pkurek77@gmail.com")
  st.divider()
  author_section("Aga Michalik", 
                "UX/UI design, business analysis.",
                "https://www.linkedin.com/",
                "https://github.com", 
                "michalika85@gmail.com")
