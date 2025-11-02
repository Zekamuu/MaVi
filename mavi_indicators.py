import jinja2
import PolygonIO as pio
import pandas as pd
import requests
from datetime import datetime, timezone, timedelta
import pytz
import numpy as np
import matplotlib.pyplot as plt
import os,sys
import numpy
import socketserver
import http.server
import pandas_ta as ta

class Indicator:
  def __init__(self, name:str):
    self.name = name
    self.colsuffice = "(" + name + ")"
    self.seperatorIndex = 1
    self.S_DF = pd.DataFrame()
    self.R_DF = pd.DataFrame()

  def GetHeader(self):
    return self.name

  def GetDetail(self):
    return "-100ATR->+100ATR"

  def _proximityOnly(self, v1, v2, atr):
    if pd.isna(v1) == False and pd.isna(v2) == False:
      if ((v1 > (v2 - atr)) and (v1 < (v2 + atr))):
        return self.visualizer.RenderProximity(v1, v2, atr)
      else:
        return self.visualizer.RenderNonProximity(v1, v2, atr)

  def _absoluteCrossOver(self, v1, v2):
    if pd.isna(v1) == False and pd.isna(v2) == False:
      if v1 > v2:
        return self.visualizer.RenderPositive(v1, v2)
      elif v1 < v2:
        return self.visualizer.RenderNegative(v1, v2) 
      else:
        return self.visualizer.RenderUnknown(v1, v2)
    else:
      return self.visualizer.RenderUnknown(v1, v2)

  def _AddGroupEnd(self):
    return self.visualizer.RenderEnd()

  def _proximityCrossOver(self, v1, v2, atr):
    if pd.isna(v1) == False and pd.isna(v2) == False:
      if ((v1 > (v2 - atr)) and (v1 < (v2 + atr))):
        return self.visualizer.RenderProximity(v1, v2, atr)#'&#x1F535;' # 0 or blue
      elif v1 > (v2 + atr):
        return self.visualizer.RenderPositive(v1, v2, atr)#'&#x1F7E9' # 1 or green
      elif v1 < (v2 - atr):
        return self.visualizer.RenderNegative(v1, v2, atr)#'&#x1F7E5' # -1 or red
      else:
        return self.visualizer.RenderUnknown(v1, v2, atr)#'&#x1F7E7' # 0 or white
    else:
      return self.visualizer.RenderUnknown(v1, v2, atr)#'&#x1F7E7' # 0 or white
    
  def _renderVPA(self, v1, v2):
    RED_CIRCLE = "&#128308"
    GREEN_CIRCLE = "&#128994"
    BLUE_CIRCLE = "&#128309"
    YELLOW_CIRCLE = "&#128993"
    BLACK_CIRCLE = "&#9899"
    WHITE_CIRCLE = "&#9898"
    BROWN_CIRCLE = "&#128996"

    RED_SQUARE = "&#128997"
    GREEN_SQUARE = "&#129001"
    BLUE_SQUARE = "&#128998"
    YELLOW_SQUARE = "&#129000"
    BLUE_SQUARE = "&#11035"
    WHITE_SQUARE = "&#11036"
    BROWN_SQUARE = "&#129003"

    WHITE_SPACE = "&nbsp;"


    if not pd.isna(v1) and not pd.isna(v2):
      returnStr = ""
      if v1 > 500 or v2 > 100:
        if v1 > 1500:
          returnStr = GREEN_SQUARE + "<br>"
        elif v1 < -1500:
          returnStr = RED_SQUARE + "<br>"
        else:
          returnStr = WHITE_SPACE + "<br>"
        
        if v2 > 200:
          returnStr = returnStr + GREEN_CIRCLE
        elif v2 < 75:
          returnStr = returnStr + RED_CIRCLE
        else:
          returnStr = returnStr + WHITE_SPACE
      return returnStr
    else:
      return ""
   
  
  def _renderText(self, v1):
    return self.visualizer.RenderText(v1)
    
  def plotText(self, x):
    self.R_DF[self.colsuffice+x + "x"] = self.S_DF.apply(lambda row: self._renderText(row[self.colsuffice+x]), axis=1)

  def plotProximityCrossOver(self, x, y):
    if(x == 'c'):
      self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._proximityCrossOver(row[x], row[self.colsuffice+y], row['proximity']), axis=1)
    elif(y == 'c'):
      self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._proximityCrossOver(row[self.colsuffice+x], row[y], row['proximity']), axis=1)
    else:
      self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._proximityCrossOver(row[self.colsuffice+x], row[self.colsuffice+y], row['proximity']), axis=1)
    # try:
    #   self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._proximityCrossOver(row[x], row[self.colsuffice+y], row['proximity']), axis=1)
    # except Exception as e:
    #   print(f"searching for {x} and {self.colsuffice+y} among {self.S_DF.columns}")
    #   print(str(e))
    #   try:
    #     self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._proximityCrossOver(row[self.colsuffice+x], row[y], row['proximity']), axis=1)
    #   except Exception as e:
    #     print(f"searchg for {self.colsuffice+x} and {y} among {self.S_DF.columns})")
    #     print(str(e))
    #     try:
    #       self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._proximityCrossOver(row[self.colsuffice+x], row[self.colsuffice+y], row['proximity']), axis=1)
    #     except Exception as e:
    #       print(f"searching for {self.colsuffice+x} and {self.colsuffice+y} among {self.S_DF.columns}")
    #       print(str(e))
    #       raise e

  def plotProximity(self, x, y):
    if(x == 'c'):
      self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y+"_p"] = self.S_DF.apply(lambda row: self._proximityOnly(row[x], row[self.colsuffice+y], row['proximity']), axis=1)
    elif(y == 'c'):
      self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y+"_p"] = self.S_DF.apply(lambda row: self._proximityOnly(row[self.colsuffice+x], row[y], row['proximity']), axis=1)
    else:
      self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y+"_p"] = self.S_DF.apply(lambda row: self._proximityOnly(row[self.colsuffice+x], row[self.colsuffice+y], row['proximity']), axis=1)

    # try:
    #   self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y+"_p"] = self.S_DF.apply(lambda row: self._proximityOnly(row[x], row[self.colsuffice+y], row['proximity']), axis=1)
    # except Exception as e:
    #   try:
    #     self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y+"_p"] = self.S_DF.apply(lambda row: self._proximityOnly(row[self.colsuffice+x], row[y], row['proximity']), axis=1)
    #   except Exception as e:
    #     self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y+"_p"] = self.S_DF.apply(lambda row: self._proximityOnly(row[self.colsuffice+x], row[self.colsuffice+y], row['proximity']), axis=1)
  
  def plotAbsoluteCrossOver(self, x, y):
    if(x == 'c'):
      self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._absoluteCrossOver(row[x], row[self.colsuffice+y]), axis=1)
    elif(y == 'c'):
      self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._absoluteCrossOver(row[self.colsuffice+x], row[y]), axis=1)
    else:
      self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._absoluteCrossOver(row[self.colsuffice+x], row[self.colsuffice+y]), axis=1)
    # try:
    #   self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._absoluteCrossOver(row[x], row[self.colsuffice+y]), axis=1)
    # except Exception as e:
    #   try:
    #     self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._absoluteCrossOver(row[self.colsuffice+x], row[y]), axis=1)
    #   except Exception as e:
    #       self.R_DF[self.colsuffice+x + "x" + self.colsuffice+y] = self.S_DF.apply(lambda row: self._absoluteCrossOver(row[self.colsuffice+x], row[self.colsuffice+y]), axis=1)

  def plotDirection(self, x):
    self.R_DF[self.colsuffice+x + "x" + self.colsuffice+"0"] =  self.S_DF.apply(lambda row: self._absoluteCrossOver(row[self.colsuffice+x], 0), axis=1)
  
  def plotVPA(self, x, y):

    if x not in self.S_DF.columns:
      raise Exception(f"Column {x} not found in the dataframe")
    if y not in self.S_DF.columns:
      raise Exception(f"Column {y} not found in the dataframe")

    self.R_DF[self.colsuffice+x + "x" ] = self.S_DF.apply(lambda row: self._renderVPA(row[x], row[y]), axis=1)

  def plotEnd(self):
    self.R_DF[self.colsuffice+str(self.seperatorIndex)] = self._AddGroupEnd()
    self.seperatorIndex = self.seperatorIndex + 1
  
  def Normalize(_Value, _Avg):
    _X = _Value / _Avg
    
    _Nor = 1.00 if _X > 1.50 else \
        0.90 if _X > 1.20 else \
        0.80 if _X > 1.00 else \
        0.70 if _X > 0.80 else \
        0.60 if _X > 0.60 else \
        0.50 if _X > 0.40 else \
        0.25 if _X > 0.20 else \
        0.1
    return _Nor

  def GenerateIndicatorInternal(self, df):
    self.S_DF = df
    self.R_DF = pd.DataFrame()
    self.GenerateIndicator(self.S_DF, self.R_DF)
    self.R_DF.columns = [f"{self.colsuffice}{col}" for col in self.R_DF.columns]
    self.R_DF = self.R_DF.round(2)
    nrdf = pd.concat([self.S_DF[["ticker","t","c"]].reset_index(drop=True), self.R_DF.reset_index(drop=True)], axis = 1)
    return nrdf

  def GeneratePivotIndicatorInternal(self, df):
    self.S_DF = df
    self.R_DF = pd.DataFrame()
    self.GenerateIndicator(self.S_DF, self.R_DF)
    self.R_DF.columns = [f"{self.colsuffice}{col}" for col in self.R_DF.columns]
    self.R_DF = self.R_DF.round(2)
    ticker = self.S_DF['ticker'].iloc[0]
    self.R_DF ['ticker'] = ticker
    self.R_DF.to_csv('LTF.csv', mode = 'a', header = True)
    return self.R_DF 

  def VisualizeDataInternal(self, df, visualizer):
    self.visualizer = visualizer
    self.seperatorIndex = 1
    self.S_DF = df
    self.R_DF = pd.DataFrame()
    self.VisualizeData()
    self.plotEnd()
    self.plotEnd()
    nrdf = pd.concat([self.S_DF[["ticker","t","proximity","c"]].reset_index(drop=True), self.R_DF.reset_index(drop=True)], axis = 1)
    return nrdf

  def VisualizePivotDataInternal(self, df, visualizer):
    self.visualizer = visualizer
    self.seperatorIndex = 1
    self.S_DF = df
    self.R_DF = pd.DataFrame()
    self.VisualizeData()
    self.plotEnd()
    self.plotEnd()
    ticker = self.S_DF['ticker'].iloc[0]
    self.R_DF['ticker'] = ticker
    self.R_DF['t'] = self.S_DF.index
    self.R_DF['t'] = pd.to_datetime(self.R_DF['t']).astype(int) // 10**6

    return self.R_DF
  
  def TestIndicator(self, ticker, fromTime, toTime, rangelenght, rangePeriod, visualizerMethod):
    self.lookBackPeriod()
    FromTimeStamp = int(datetime.strptime(fromTime, "%Y-%m-%d").timestamp() * 1000)
    FromTimeStampWithLookBack = FromTimeStamp - (self.lookBackPeriod() * 24 * 60 * 60 * 1000) 
    ToTimeStamp = int(datetime.strptime(toTime, "%Y-%m-%d").timestamp() * 1000)
    
    url = ('https://api.polygon.io/v2/aggs/ticker/'+ticker+'/range/'+ str(rangelenght) +'/'+rangePeriod+'/'+str(int(FromTimeStampWithLookBack))+'/'+ str(int(ToTimeStamp)) +'?adjusted=true&sort=asc&limit=50000&apiKey=XXX')
    print(url)
    response = requests.get(url)
    payload = response.json()
    if payload['status'] == 'DELAYED' or payload['status'] == 'OK':
        if 'results' in payload:
            df = pd.json_normalize(payload['results'])
            if 'next_url' in payload:
                while 'next_url' in payload:
                    url = (str(payload['next_url']) + '&apiKey=XXX')
                    response = requests.get(url)
                    payload = response.json()
                    if 'results' in payload:
                        df = pd.concat([df, pd.json_normalize(payload['results'])])
        
            df['ticker'] = ticker
            df['datetime'] = df['t'].apply(pio.convert_timestamp)
            #df['MCap'] = marketCap
            df['date'] = pd.to_datetime(df['t'], errors='coerce').dt.date
            df['time'] = pd.to_datetime(df['t'], errors='coerce').dt.time
            df['week_num'] = pd.to_datetime(df['t'], errors='coerce').dt.isocalendar().week
            df['month_num'] = pd.to_datetime(df['t'], errors='coerce').dt.month
            df['year'] = pd.to_datetime(df['t'], errors='coerce').dt.year
            df['quarter'] = pd.to_datetime(df['t'], errors='coerce').dt.quarter
            df['day_of_week'] = pd.to_datetime(df['t'], errors='coerce').dt.dayofweek   
            df['RegularTime'] = (df['time'] >= datetime.strptime('14:30', '%H:%M').time()) & (df['time'] <= datetime.strptime('21:00', '%H:%M').time())
            indf = self.GenerateIndicatorInternal(df, 1)
            vdf = self.VisualizeDataInternal(indf, visualizerMethod())
            
            current_datetime = datetime.now().strftime("%Y%m%d%H%M%S")
            templateLoader = jinja2.FileSystemLoader(searchpath="./")
            templateEnv = jinja2.Environment(loader=templateLoader)
            TEMPLATE_FILE = "Template.html"
            template = templateEnv.get_template(TEMPLATE_FILE)
            vdf = vdf[vdf["t"] > FromTimeStamp]
            outputText = template.render(data = vdf, datetime=datetime)
            with open(current_datetime + ".html", "w") as file:
              file.write(outputText)

            PORT = 8000
            DIRECTORY = "."  # Replace with the directory containing output.html

            Handler = http.server.SimpleHTTPRequestHandler

            with socketserver.TCPServer(("", PORT), Handler) as httpd:
                print(f"Server started at port {PORT}")
                httpd.serve_forever()
                