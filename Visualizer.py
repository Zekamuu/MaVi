import requests
import asyncio
import aiohttp
import pandas as pd
import PolygonIO as pio
import mavi_indicators as mavi
import time
import threading
from datetime import datetime, timedelta
import logging
import logging.handlers
#from MPSlicer import MPSlicer 
import multiprocessing as mp
import jinja2
import IndicatorLoader as il
import re
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import re

pd.set_option('display.width', 1000)
pd.set_option('display.max_columns', None)

class Visualizer:
  def __init__(self):
    pass
  def RenderPositive(self, v1, v2, p):
    return ""
  def RenderNegative(self, v1, v2, p):
    return ""
  def RenderProximity(self, v1, v2, p):
    return ""
  def RenderNonProximity(self, v1, v2, p):
    return ""
  def RenderEnd(self):
    return ""
  def RenderUnknown(self, v1, v2, p):
    return ""

class DefaultVisualizer(Visualizer):
  def __init__(self):
    super().__init__()
  def RenderPositive(self, v1, v2, p):
    return "#00FF00"
  def RenderNegative(self, v1, v2, p):
    return "#FF0000"
  def RenderProximity(self, v1, v2, p):
    return "#0000FF"
  def RenderNonProximity(self, v1, v2, p):
    return "#FFFFFF"
  def RenderEnd(self):
    return "#000000"
  def RenderUnknown(self, v1="", v2="", p=""):
    return "#000000"

class HTMLVisualizer(Visualizer):
  def __init__(self):
    super().__init__()
  def RenderPositive(self, v1, v2, p=0):
    return "&#x1F7E9"
  def RenderNegative(self, v1, v2, p=0):
    return "&#x1F7E5"
  def RenderProximity(self, v1, v2, p=0):
    return "&#x1F535"
  def RenderNonProximity(self, v1, v2, p=0):
    return "&#x1F7E7"
  def RenderEnd(self):
    return "*" # "&#x25A0"
  def RenderCenter(self):
    return "|"
  def RenderText(self, v1):
    return str(v1)
  def RenderUnknown(self, v1=0, v2=0, v3=0):
    return ""
  def RenderVPA(self, volume, price):
    return volume + price
  
   

class NumericVisualizer(Visualizer):
  def __init__(self):
    super().__init__()
  def RenderPositive(self, v1, v2, p):
    return 1
  def RenderNegative(self, v1, v2, p):
    return -1
  def RenderProximity(self, v1, v2, p):
    return 0
  def RenderNonProximity(self, v1, v2, p):
    return ""
  def RenderEnd(self):
    return "|" 
  def RenderUnknown(self, v1="", v2="", p=""):
    return "-"     
  
class AsISVisualizer(Visualizer):
  def __init__(self):
    super().__init__()
  def RenderPositive(self, v1, v2, p=0):
    return "[ {:.1f} {:.1f} {:.1f} ]".format(v1, v2, p)
  def RenderNegative(self, v1, v2, p=0):
    return "[ {:.1f} {:.1f} {:.1f} ]".format(v1, v2, p)
  def RenderProximity(self, v1, v2, p=0):
    return "P [ {:.1f} {:.1f} {:.1f} ]".format(v1, v2, p)
  def RenderNonProximity(self, v1, v2, p=0):
    return "[ {:.1f} {:.1f} {:.1f} ]".format(v1, v2, p)
  def RenderEnd(self):
    return "|" 
  def RenderUnknown(self, v1=0, v2=0, p=0):
    return "[ {:.1f} {:.1f} {:.1f} ]".format(v1, v2, p)

def generateHTML(config, df):

  templateLoader = jinja2.FileSystemLoader(searchpath=config["RootFolder"] + config["TemplatesFolder"])
  templateEnv = jinja2.Environment(loader=templateLoader)
  if config['slice'] == 1:
    TEMPLATE_FILE = "Base-1Ticker.Template"
  else:
    TEMPLATE_FILE = "Base.Template"
  template = templateEnv.get_template(TEMPLATE_FILE)
  outputText = template.render(data = df, datetime=datetime, ColNameFormatter=ColNameFormatter)
  with open(f"{config['RootFolder']}{config['GeneratedHTMLFolder']}{config['rangelenght']}{config['rangePeriod']}.html", "w") as file:
    file.write(outputText)

def generateNewsHTML(config, newsDictionary, newsType):

  templateLoader = jinja2.FileSystemLoader(searchpath=config["RootFolder"] + config["TemplatesFolder"])
  templateEnv = jinja2.Environment(loader=templateLoader)
  TEMPLATE_FILE = newsType + ".Template"
  template = templateEnv.get_template(TEMPLATE_FILE)
  outputText = template.render(newsDictionary = newsDictionary, datetime=datetime, ColNameFormatter=ColNameFormatter)
  with open(f"{config['RootFolder']}{config['GeneratedHTMLFolder']}{config['rangelenght']}{config['rangePeriod']}-{newsType}.html", "w") as file:
    file.write(outputText)

def convert_timestamp(x):
  return datetime.fromtimestamp(x / 1000)

def GetDeltaFile():
  url = ('https://api.polygon.io/v2/snapshot/locale/us/markets/stocks/tickers?apiKey=XXX')
  response = requests.get(url)
  try:
    payload = response.json()
  except requests.JSONDecodeError as e:
    raise Exception("1. " + str(response.text) + " threw exception " + str(e) + " for URL " + url)

  if payload['status'] == 'DELAYED' or payload['status'] == 'OK':
    if 'tickers' in payload:
      df = pd.json_normalize(payload['tickers'])
      return df, payload['status']
  elif payload['status'] == 'ERROR':
    raise Exception(url + "\n" + payload['error'])
  else:
    raise Exception(url + "\n" + payload['Dont Know whats is happening'])

def ColNameFormatter(name):
  pattern = r"\((.*?)\)"
  replaced_text = re.sub(pattern, "", name)
  return replaced_text

def GenerateData(config, logging):
    
  # log_filename = 'log.txt'
  # log_handler = logging.handlers.RotatingFileHandler(log_filename, maxBytes=1024*1024, backupCount=5)
  # log_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
  # log_handler.setFormatter(log_formatter)

  # logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
  # logging.info("Starting the application")

  # logging.info(f"Config: {config}")

  # logging.getLogger().addHandler(log_handler)


  deltabase_df, status = GetDeltaFile()
  deltabase_df = deltabase_df.rename(columns={'min.c': 'c'})
  deltabase_df = deltabase_df.rename(columns={'min.t': 't'})

  proximityDF = pio.ReadDataFrameFromFile(logging, config, "P","ind", "",0, tail=0)
  proximityDF = proximityDF.sort_values(by=['ticker', 't'], ascending=[True, True])

  if(config["slice"] > 0):
    aggrigateProximityDF = proximityDF.groupby('ticker').tail(config["slice"])
  else:
    aggrigateProximityDF = proximityDF

  aggrigateProximityDF = aggrigateProximityDF[['ticker','t','(P)atrema']]
  aggrigateProximityDF = aggrigateProximityDF.rename(columns={'(P)atrema': 'proximity'})
  aggrigateProximityDF['proximity'] = aggrigateProximityDF['proximity'] * config['proximityFactor']

  indicators = il.LoadIndicators(config["RootFolder"] + config["CoreIndicatorsFolder"], config["indicators"])
  aggrigateIndDF = pd.DataFrame()

  sortOrderDF = pd.DataFrame()

  for indicator in indicators: #@@@@@@@@@@@@@@@@@@ (1 FOR) For Each Indicator
    indDF = pio.ReadDataFrameFromFile(logging, config, indicator.name,"ind", "",0, tail=0)
    indDF = indDF.sort_values(by=['ticker', 't'], ascending=[True, True])
    
    if(config["slice"] > 0):
      indDF_grouped = indDF.groupby('ticker').tail(config["slice"])
    else:
      indDF_grouped = indDF

    
    indDF_grouped = pd.merge(left=indDF_grouped, right = aggrigateProximityDF, on=['ticker', 't'], how='inner')

    delta_indDF_grouped = indDF_grouped.groupby('ticker').tail(1)

    for ticker in delta_indDF_grouped['ticker']:
      try:
        delta_indDF_grouped.loc[delta_indDF_grouped['ticker'] == ticker, 't'] = deltabase_df.loc[deltabase_df['ticker'] == ticker, 't'].values[0]
        delta_indDF_grouped.loc[delta_indDF_grouped['ticker'] == ticker, 'c'] = deltabase_df.loc[deltabase_df['ticker'] == ticker, 'c'].values[0]
      except Exception as e:
        logging.error(f"Error getting delta for {ticker}: {e}")

    
    indDF_grouped = pd.concat([indDF_grouped, delta_indDF_grouped])
    
    visualizationDF_new = indicator.VisualizeDataInternal(indDF_grouped, HTMLVisualizer())
    if(aggrigateIndDF.empty):
      aggrigateIndDF = visualizationDF_new
      #aggrigateIndDF = aggrigateIndDF.merge(allTickers[['ticker','Market Capitalization']], on='ticker', how='inner')
    else:
      aggrigateIndDF = pd.merge(left=aggrigateIndDF, right = visualizationDF_new, on=['ticker', 't'], how='inner')
      aggrigateIndDF = aggrigateIndDF.drop(aggrigateIndDF.filter(like='_y').columns, axis=1)
      aggrigateIndDF.columns = [col.replace('_x', '') for col in aggrigateIndDF.columns]

  #aggrigateIndDF = aggrigateIndDF.sort_values(by=['Market Capitalization','t'], ascending=[False, True])
  aggrigateIndDF = SortAndFilterData(config, aggrigateIndDF, sortOrderDF)

  #aggrigateIndDF = aggrigateIndDF.drop(columns=['Market Capitalization','c','proximity'])

  # plus = aggrigateIndDF[aggrigateIndDF['ticker'].isin(config['positions'])]
  # minus = aggrigateIndDF[~aggrigateIndDF['ticker'].isin(config['positions'])]
  # aggrigateIndDF = pd.concat([plus, minus])
  
  return aggrigateIndDF


def SortAndFilterData(config, df, indicatorDF):
  # def find_text_inside_parentheses(text):
  #   pattern = r"\((.*?)\)"
  #   match = re.search(pattern, text)
  #   if match:
  #     return match.group(1)
  #   else:
  #     return ""
  
  # def find_text_after_parentheses(text):
  #   pattern = r"\)(.*?)$"
  #   match = re.search(pattern, text)
  #   if match:
  #     return match.group(1)
  #   else:
  #     return ""
    


  #-----------------------------------Begin indicator Sort and Filter -----------------------------------
  

  if(config["sortindicator"] == "FINBASE"):
    allTickers = pd.read_csv(config["RootFolder"] + config["MetaDataFolder"] + config['allTickerFileName'])
    allTickers = allTickers.sort_values(by=config["sortcolumn"], ascending=config['sortasc'])
    sortOrderDF = allTickers

  else:
    sortOrderDF = pio.ReadDataFrameFromFile(logging, config, config["sortindicator"] ,"ind")
    sortOrderDF = sortOrderDF.groupby('ticker').tail(1)

    for column in sortOrderDF.columns:
      if '(' in column:
        sortOrderDF[column] = pd.to_numeric(sortOrderDF[column])
    sortOrderDF = sortOrderDF.sort_values(by=config['sortcolumn'], ascending=config['sortasc'])


  if config["filteroperation"] == ">":
    sortOrderDF = sortOrderDF[sortOrderDF[config['filtercolumn']] > config['filtervalue']]
  elif config["filteroperation"] == "<":
    sortOrderDF = sortOrderDF[sortOrderDF[config['filtercolumn']] < config['filtervalue']]
  elif config["filteroperation"] == "=":
    sortOrderDF = sortOrderDF[sortOrderDF[config['filtercolumn']] == config['filtervalue']]
  elif config["filteroperation"] == "!=":
    sortOrderDF = sortOrderDF[sortOrderDF[config['filtercolumn']] != config['filtervalue']]


  #-----------------------------------End indicator Sort and Filter -------------------------------------
  aggrigateDF = pd.DataFrame()
  for ticker in sortOrderDF['ticker']:
    ticker_rows = df[df['ticker'] == ticker]
    aggrigateDF = pd.concat([aggrigateDF, ticker_rows], ignore_index=True)
  return aggrigateDF
  

def ReadNewsSpreadsheet(config, sheetname):
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    credentials = ServiceAccountCredentials.from_json_keyfile_name(config["RootFolder"] + config["MetaDataFolder"] + 'credentials.json', scope)

    # Authenticate and open the spreadsheet
    client = gspread.authorize(credentials)
    # List all spreadsheets
    spreadsheets = client.openall()
    for spreadsheet in spreadsheets:
        print(spreadsheet.title)

    spreadsheet = client.open('News')
    sheet = spreadsheet.worksheet(sheetname)

    # Get all values from the sheet
    data = sheet.get_all_values()
    newsdf = pd.DataFrame(data[1:], columns=data[0])

    return newsdf

def GenerateNewsData(config, tickerdf, TypeofNews):
    newsdf = ReadNewsSpreadsheet(config, TypeofNews)

    if TypeofNews == "Earnings":
      newsdf = newsdf.sort_values(by=['Date', 'Weight'], ascending=[True, False])

    news = {}
    for index, row in newsdf.iterrows():
        tickers = row['Tickers'].split(',')
        newsAggrigateDF = pd.DataFrame()
        for ticker in tickers:
            newsAggrigateDF = pd.concat([newsAggrigateDF, tickerdf[tickerdf['ticker'] == ticker]], ignore_index=True)
        news[row['ID']] = [row, newsAggrigateDF]
    return news

    #generateHTML(f"{configx['rangelenght']}{configx['rangePeriod']}.html", df)]
    #startHost()