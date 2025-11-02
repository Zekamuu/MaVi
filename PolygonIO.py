import asyncio
import queue
import aiohttp
import pandas as pd
from datetime import datetime, timezone, timedelta
import os
from collections import deque
import numpy as np

TickerDFDic = {}

def writeToFile(config, baseDF):

    #file = config['rootFolder'] + f"base_data_{config['rangelenght']}{config['rangePeriod']}{config['fileExtension']}"
    file = GetFileName(config, "base", "data")
    
    os.makedirs(os.path.dirname(file), exist_ok=True)

    if os.path.exists(file):
        baseDF.to_csv(file,  index=False, compression=config['fileCompression'], mode='a', header=False)
    else:
        baseDF.to_csv(file,  index=False, compression=config['fileCompression'])

def WriteToFile(config, indicatorName, indicatorDF, visualizationDF):


    #indicatorFile = config['rootFolder'] + f"{indicatorName}_data_{config['rangelenght']}{config['rangePeriod']}{config['fileExtension']}"
    #visualizationFile = config['rootFolder'] + f"{indicatorName}_viz_{config['rangelenght']}{config['rangePeriod']}{config['fileExtension']}"

    indicatorFile = GetFileName(config, indicatorName, "data")
    visualizationFile = GetFileName(config, indicatorName, "viz")
    
    os.makedirs(os.path.dirname(indicatorFile), exist_ok=True)
    os.makedirs(os.path.dirname(visualizationFile), exist_ok=True)
    
    if os.path.exists(indicatorFile):
        indicatorDF.to_csv(indicatorFile,  index=False, compression=config['fileCompression'], mode='a', header=False)
    else:
        indicatorDF.to_csv(indicatorFile,  index=False, compression=config['fileCompression'])

    if os.path.exists(visualizationFile):
        visualizationDF.to_csv(visualizationFile,  index=False, compression=config['fileCompression'], mode='a', header=False)
    else:   
        visualizationDF.to_csv(visualizationFile,  index=False, compression=config['fileCompression'])

def GetFileName(config, indicatorName="base", type="data", ticker ="", slice = 0, page_no = 0):    
    file = config['RootFolder'] + config['GeneratedIndicatorDataFolder'] + f"{indicatorName}_{type}_{config['rangelenght']}{config['rangePeriod']}_pg{page_no}"
    if slice > 0:
        file = file + f"_slice{slice}"
    file = file + config['fileExtension']
    return file

def ReadDataFrameFromFile(ilogging, config, indicatorName="base", type="data", ticker ="", slice = 0, tail = 0):    
    allTickerDF = pd.DataFrame()
    
    for i in range(1, 100):
        file = GetFileName(config, indicatorName, type, ticker, slice, i)
        if os.path.exists(file):
            tickerDF = pd.read_csv(file)
            tickerDF.sort_values(by=['t'], inplace=True)
            if ticker != "":
                tickerDF = tickerDF[tickerDF['ticker'] == ticker]
            if tail > 0:
                tickerDF = tickerDF.tail(tail)
            allTickerDF = pd.concat([allTickerDF, tickerDF])
            ilogging.info(f"Read {tickerDF.shape[0]} records from {file}")
        else:
            break
    ilogging.info(f"Read {allTickerDF.shape[0]} records from {indicatorName} {type}")
    return allTickerDF

def convert_timestamp(x):
  return datetime.fromtimestamp(x / 1000)

async def GetTickerHistory(ilogging, session, ticker, marketCap, rangeLenght, rangePeriod, frm, to):
  
  url = ('https://api.polygon.io/v2/aggs/ticker/'+ticker+'/range/'+ str(rangeLenght) +'/'+rangePeriod+'/'+frm+'/'+ to +'?adjusted=true&sort=asc&limit=50000&apiKey=XXX')
  ilogging.info(url)
  async with session.get(url) as response:
        payload = await response.json()
        if payload['status'] == 'DELAYED' or payload['status'] == 'OK':
            if 'results' in payload:
                df = pd.json_normalize(payload['results'])
                if 'next_url' in payload:
                    while 'next_url' in payload:
                        url = (str(payload['next_url']) + '&apiKey=XXX')
                        async with session.get(url) as response:
                            payload = await response.json()
                            if 'results' in payload:
                                df = pd.concat([df, pd.json_normalize(payload['results'])])
            
                df['ticker'] = ticker
                df['datetime'] = df['t'].apply(convert_timestamp)
                #df['MCap'] = marketCap
                df['date'] = pd.to_datetime(df['datetime'], errors='coerce').dt.date
                df['time'] = pd.to_datetime(df['datetime'], errors='coerce').dt.time
                df['week_num'] = pd.to_datetime(df['datetime'], errors='coerce').dt.isocalendar().week
                df['month_num'] = pd.to_datetime(df['datetime'], errors='coerce').dt.month
                df['year'] = pd.to_datetime(df['datetime'], errors='coerce').dt.year
                df['quarter'] = pd.to_datetime(df['datetime'], errors='coerce').dt.quarter
                df['day_of_week'] = pd.to_datetime(df['datetime'], errors='coerce').dt.dayofweek   
                df['RegularTime'] = (df['time'] >= datetime.strptime('14:30', '%H:%M').time()) & (df['time'] <= datetime.strptime('21:00', '%H:%M').time())
                TickerDFDic[ticker] = df
                return f"{ticker} - {df.shape[0]} records"
        elif payload['status'] == 'ERROR':
            raise Exception(url + "\n" + payload['error'])
        else:
            raise Exception(url + "\n dont know what is happening \n" + payload['message'])
        
