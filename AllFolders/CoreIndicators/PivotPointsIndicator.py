from mavi_indicators import Indicator
import pandas_ta as ta
import numpy as np
import pandas as pd

class PivotPoints(Indicator):

  def __init__(self):
    super().__init__("PP")

  def GetDetail(self):
    return "Weekly|Monthly|Quarterly|"
  
  def lookBackPeriod(self):
    return 361

  def GenerateIndicator(self, df, rdf):
    #now = datetime.strptime(df.tail(1)["datetime"].values[0], '%Y-%m-%dT%H:%M:%S')
    now = df.tail(1)["datetime"].values[0]
    if(type(now) == np.datetime64):
      now = pd.to_datetime(now) 
    rdf1 = self._AddPivotPoints_Weekly(df,now)
    rdf2 = self._AddPivotPoints_Monthly(df,now)
    rdf3 = self._AddPivotPoints_Quarterly(df,now)
    tdf = pd.concat([rdf1.reset_index(drop=True), rdf2.reset_index(drop=True), rdf3.reset_index(drop=True)], axis = 1)
    for col in tdf:
      rdf[col] = tdf[col]

  def VisualizeData(self):
    self.plotProximityCrossOver('c','prior_week_s1')
    self.plotProximityCrossOver('c','prior_week_s2')
    self.plotProximityCrossOver('c','prior_week_s3')
    self.plotProximityCrossOver('c','prior_week_p')
    self.plotProximityCrossOver('c','prior_week_r1')
    self.plotProximityCrossOver('c','prior_week_r2')
    self.plotProximityCrossOver('c','prior_week_r3')

    self.plotEnd()

    self.plotProximityCrossOver('c','prior_month_s1')
    self.plotProximityCrossOver('c','prior_month_s2')
    self.plotProximityCrossOver('c','prior_month_s3')
    self.plotProximityCrossOver('c','prior_month_p')
    self.plotProximityCrossOver('c','prior_month_r1')
    self.plotProximityCrossOver('c','prior_month_r2')
    self.plotProximityCrossOver('c','prior_month_r3')

    self.plotEnd()

    self.plotProximityCrossOver('c','prior_quarter_s1')
    self.plotProximityCrossOver('c','prior_quarter_s2')
    self.plotProximityCrossOver('c','prior_quarter_s3')
    self.plotProximityCrossOver('c','prior_quarter_p')
    self.plotProximityCrossOver('c','prior_quarter_r1')
    self.plotProximityCrossOver('c','prior_quarter_r2')
    self.plotProximityCrossOver('c','prior_quarter_r3')


  def _AddPivotPoints_Weekly(self, df, now):
    current_week_number = now.isocalendar().week
    current_year_number = now.year

    prior_week_number = 0
    prior_week_year_number = 0

    if current_week_number == 1:
      prior_week_number = 54
      prior_week_year_number = current_year_number - 1
    else:
      prior_week_number = current_week_number - 1
      prior_week_year_number = current_year_number

    prior_week_df = df[ (df['week_num'] == prior_week_number) & (df['year'] == prior_week_year_number) ]

    prior_week_high = prior_week_df['h'].max()
    prior_week_low = prior_week_df['l'].min()
    try:
      prior_week_close = prior_week_df.iloc[-1]['c']
    except Exception as e:
      prior_week_close = (prior_week_high + prior_week_low) / 2
    prior_week_p = (prior_week_high + prior_week_close + prior_week_low ) / 3
    prior_week_pivotrange = prior_week_high - prior_week_low
    prior_week_s1 = prior_week_p - (.382 * (prior_week_pivotrange))
    prior_week_s2 = prior_week_p - (.618 * (prior_week_pivotrange))
    prior_week_s3 = prior_week_p - (1 * (prior_week_pivotrange))
    prior_week_r1 = prior_week_p + (.382 * (prior_week_pivotrange))
    prior_week_r2 = prior_week_p + (.618 * (prior_week_pivotrange))
    prior_week_r3 = prior_week_p + (1 * (prior_week_pivotrange))

    resultdf = pd.DataFrame()
    resultdf["prior_week_high"] = np.where(df["week_num"] == current_week_number, prior_week_high, np.NaN)
    resultdf["prior_week_low"] = np.where(df["week_num"] == current_week_number, prior_week_low, np.NaN)
    resultdf["prior_week_close"] = np.where(df["week_num"] == current_week_number, prior_week_close, np.NaN)
    resultdf["prior_week_p"] = np.where(df["week_num"] == current_week_number, prior_week_p, np.NaN)
    resultdf["prior_week_s1"] = np.where(df["week_num"] == current_week_number, prior_week_s1, np.NaN)
    resultdf["prior_week_s2"] = np.where(df["week_num"] == current_week_number, prior_week_s2, np.NaN)
    resultdf["prior_week_s3"] = np.where(df["week_num"] == current_week_number, prior_week_s3, np.NaN)
    resultdf["prior_week_r1"] = np.where(df["week_num"] == current_week_number, prior_week_r1, np.NaN)
    resultdf["prior_week_r2"] = np.where(df["week_num"] == current_week_number, prior_week_r2, np.NaN)
    resultdf["prior_week_r3"] = np.where(df["week_num"] == current_week_number, prior_week_r3, np.NaN)
    return resultdf

  def _AddPivotPoints_Monthly(self, df, now):
    current_month_number = now.month
    current_year_number = now.year

    prior_month_number = 0
    prior_month_year_number = 0

    if current_month_number == 1:
      prior_month_number = 12
      prior_month_year_number = current_year_number - 1
    else:
      prior_month_number = current_month_number - 1
      prior_month_year_number = current_year_number

    prior_month_df = df[ (df['month_num'] == prior_month_number) & (df['year'] == prior_month_year_number) ]

    prior_month_high = prior_month_df['h'].max()
    prior_month_low = prior_month_df['l'].min()
    try:
      prior_month_close = prior_month_df.iloc[-1]['c']
    except Exception as e:
      prior_month_close = (prior_month_high + prior_month_low) / 2
    prior_month_p = (prior_month_high + prior_month_close + prior_month_low ) / 3
    prior_month_pivotrange = prior_month_high - prior_month_low
    prior_month_s1 = prior_month_p - (.382 * (prior_month_pivotrange))
    prior_month_s2 = prior_month_p - (.618 * (prior_month_pivotrange))
    prior_month_s3 = prior_month_p - (1 * (prior_month_pivotrange))
    prior_month_r1 = prior_month_p + (.382 * (prior_month_pivotrange))
    prior_month_r2 = prior_month_p + (.618 * (prior_month_pivotrange))
    prior_month_r3 = prior_month_p + (1 * (prior_month_pivotrange))

    resultdf = pd.DataFrame()
    resultdf["prior_month_high"] = np.where(df["month_num"] == current_month_number, prior_month_high, np.NaN)
    resultdf["prior_month_low"] = np.where(df["month_num"] == current_month_number, prior_month_low, np.NaN)
    resultdf["prior_month_close"] = np.where(df["month_num"] == current_month_number, prior_month_close, np.NaN)
    resultdf["prior_month_p"] = np.where(df["month_num"] == current_month_number, prior_month_p, np.NaN)
    resultdf["prior_month_s1"] = np.where(df["month_num"] == current_month_number, prior_month_s1, np.NaN)
    resultdf["prior_month_s2"] = np.where(df["month_num"] == current_month_number, prior_month_s2, np.NaN)
    resultdf["prior_month_s3"] = np.where(df["month_num"] == current_month_number, prior_month_s3, np.NaN)
    resultdf["prior_month_r1"] = np.where(df["month_num"] == current_month_number, prior_month_r1, np.NaN)
    resultdf["prior_month_r2"] = np.where(df["month_num"] == current_month_number, prior_month_r2, np.NaN)
    resultdf["prior_month_r3"] = np.where(df["month_num"] == current_month_number, prior_month_r3, np.NaN)

    return resultdf

  def _AddPivotPoints_Quarterly(self, df, now):
    current_quarter_number = (now.month - 1) // 3 + 1
    current_year_number = now.year

    prior_quarter_number = 0
    prior_quarter_year_number = 0

    if current_quarter_number == 1:
      prior_quarter_number = 4
      prior_quarter_year_number = current_year_number - 1
    else:
      prior_quarter_number = current_quarter_number - 1
      prior_quarter_year_number = current_year_number

    prior_quarter_df = df[ (df['quarter'] == prior_quarter_number) & (df['year'] == prior_quarter_year_number) ]

    prior_quarter_high = prior_quarter_df['h'].max()
    prior_quarter_low = prior_quarter_df['l'].min()
    try:
      prior_quarter_close = prior_quarter_df.iloc[-1]['c']
    except Exception as e:
      prior_quarter_close = (prior_quarter_high + prior_quarter_low) / 2


    prior_quarter_p = (prior_quarter_high + prior_quarter_close + prior_quarter_low ) / 3
    prior_quarter_pivotrange = prior_quarter_high - prior_quarter_low
    prior_quarter_s1 = prior_quarter_p - (.382 * (prior_quarter_pivotrange))
    prior_quarter_s2 = prior_quarter_p - (.618 * (prior_quarter_pivotrange))
    prior_quarter_s3 = prior_quarter_p - (1 * (prior_quarter_pivotrange))
    prior_quarter_r1 = prior_quarter_p + (.382 * (prior_quarter_pivotrange))
    prior_quarter_r2 = prior_quarter_p + (.618 * (prior_quarter_pivotrange))
    prior_quarter_r3 = prior_quarter_p + (1 * (prior_quarter_pivotrange))

    resultdf = pd.DataFrame()
    resultdf["prior_quarter_high"] = np.where(df["quarter"] == current_quarter_number, prior_quarter_high, np.NaN)
    resultdf["prior_quarter_low"] = np.where(df["quarter"] == current_quarter_number, prior_quarter_low, np.NaN)
    resultdf["prior_quarter_close"] = np.where(df["quarter"] == current_quarter_number, prior_quarter_close, np.NaN)
    resultdf["prior_quarter_p"] = np.where(df["quarter"] == current_quarter_number, prior_quarter_p, np.NaN)
    resultdf["prior_quarter_s1"] = np.where(df["quarter"] == current_quarter_number, prior_quarter_s1, np.NaN)
    resultdf["prior_quarter_s2"] = np.where(df["quarter"] == current_quarter_number, prior_quarter_s2, np.NaN)
    resultdf["prior_quarter_s3"] = np.where(df["quarter"] == current_quarter_number, prior_quarter_s3, np.NaN)
    resultdf["prior_quarter_r1"] = np.where(df["quarter"] == current_quarter_number, prior_quarter_r1, np.NaN)
    resultdf["prior_quarter_r2"] = np.where(df["quarter"] == current_quarter_number, prior_quarter_r2, np.NaN)
    resultdf["prior_quarter_r3"] = np.where(df["quarter"] == current_quarter_number, prior_quarter_r3, np.NaN)

    return resultdf