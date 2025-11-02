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
import os
import traceback
import IndicatorLoader as il
import Visualizer as vis

config = {

"fileCompression":None,
"fileExtension":".csv",

"RootFolder":'./AllFolders/',
"GeneratedIndicatorDataFolder":"GeneratedIndicatorData/",
"GeneratedHTMLFolder":"GeneratedHTML/",
"CoreIndicatorsFolder":"CoreIndicators" ,
"MetaDataFolder":"MetaData/",
"TemplatesFolder":"Templates/",
"LogFolder":"Log/",

"dayslength":{"day":365, "hour":30, "minute":5, "week":2000},
"maxTickers":500,
"TickersPerPage":500,
"regularHoursOnly":True,
"allTickerFileName":'america_2024-02-15_3c915.csv',
"indicators":[  "MA", "Range", "Gap", "ATR", "AvgVolumn", "PP"],
#"indicators":[ "AvgVolumn"],
"proximityFactor":0.2,
"MultiProcessing":True,


#"sortindicator":"ATR",
#"sortcolumn":"(ATR)Volatality",
#"filtercolumn":"(ATR)Volatality",
"sortindicator":"FINBASE",
"sortcolumn":"Market Capitalization",
"filtercolumn":"Market Capitalization",
"sortasc":False,
"filteroperation":">",
"filtervalue":1000000000,

"slice":10,
"positions":['ADBE', 'ABBV', 'MCD','XOM', 'AMZN','GOOG', 'DIS', 'AMD'],
"generateBaseData":True,
"generateHTMLData":True,
"generateNewsData":True,
#"newsTypes":["News", "Lists"]
"newsTypes":["Earnings"]


}

def convert_timestamp(x):
    return datetime.fromtimestamp(x / 1000)

async def FetchIndicatorDataFromPolygonAPI(ilogging, existingData):
    procedur_start_time = time.time()
    async with aiohttp.ClientSession() as session:
        allTickers = pd.read_csv(config["RootFolder"] + config["MetaDataFolder"] + config['allTickerFileName'])
        allTickers = allTickers.sort_values(by='Market Capitalization', ascending=False)
        allTickers = allTickers[~allTickers['ticker'].str.contains('/')]
        tasks = []
        i = 1
        for index, allTickersrow in  allTickers.iterrows():
            todaysDate =  datetime.strptime(config['TodaysDateTime'], "%Y-%m-%d %H:%M:%S")
            todaysDateAsNum = int(todaysDate.timestamp() * 1000)
            timedeltadays = timedelta(days=config['dayslength'][config['rangePeriod']] * config['rangelenght'])
            lud = todaysDate - timedelta(days=timedeltadays.days)
            lud = int(lud.timestamp()) 

            if len(existingData) > 0 and allTickersrow['ticker'] in existingData.groups.keys():
                lud = existingData.get_group(allTickersrow['ticker']).tail(1)['t'].values[0]
                lud = lud / 1000

            date_time = datetime.fromtimestamp(lud)
            if(config["rangePeriod"] == "hour"):
                date_time += timedelta(hours=1)
            elif(config["rangePeriod"] == "minute"):
                date_time += timedelta(minutes=15)
            elif(config["rangePeriod"] == "day"):
                date_time += timedelta(days=1)
            lud = int(date_time.timestamp() * 1000)
            if todaysDateAsNum > lud:
                task = asyncio.ensure_future(pio.GetTickerHistory(ilogging, session, allTickersrow['ticker'], 1000, str(config['rangelenght']), config['rangePeriod'], str(lud), str(todaysDateAsNum)))
                tasks.append(task)
            else:
                ilogging.info(f"Skipping {allTickersrow['ticker']} as it is already up to date with from date {lud} to to date {todaysDateAsNum}")
            i = i + 1
            if i > config["maxTickers"]:
                break
            
        results = await asyncio.gather(*tasks)
        
        for result in results:
            ilogging.info(f"result: {result}")
    procedure_end_time = time.time()
    ilogging.info(f"Total time taken: {round(procedure_end_time - procedur_start_time, 2)}s")



def process_indicator(ilogging, indicator, existingData, part_dict, page_no):
    process_id = os.getpid()
    process_name = mp.current_process().name
    procedure_start_time = time.time()
    #jslicer = MPSlicer([indicator])
    i = 0
    aggrigateIndicatorDF = pd.DataFrame()
    #aggrigateVisualizationDF = pd.DataFrame()

    for newData in part_dict:
        try:
            start_time = time.time()
            tickerName = newData.head(1)['ticker'][0]
            i = i + 1
            existingDataLog = "[0-0]"
            if len(existingData) > 0 and tickerName in existingData.groups.keys():
                
                existingDataDF = existingData.get_group(tickerName)
                existingDataLog = f"[{existingDataDF.shape[0]}"
                existingDataDF = existingDataDF.tail(indicator.lookBackPeriod())
                existingDataLog = existingDataLog + f"-{existingDataDF.shape[0]}]"

                baseDF = pd.concat([existingDataDF, newData], ignore_index=True)
                indicatorDF = indicator.GenerateIndicatorInternal(baseDF)
                indicatorDF_new = indicatorDF.tail(newData.shape[0])
                #visualizationDF_new = indicator.VisualizeDataInternal(indicatorDF_new, mavi.HTMLVisualizer())
            else:
                indicatorDF_new = indicator.GenerateIndicatorInternal(newData)
                #visualizationDF_new = indicator.VisualizeDataInternal(indicatorDF_new, mavi.HTMLVisualizer())    
            end_time = time.time()
            #ilogging.info(f"{process_id}-{process_name},{indicator.name},[{page_no}-{i}],{tickerName},{existingDataLog}, [{newData.shape[0]}-{indicatorDF_new.shape[0]}-{visualizationDF_new.shape[0]}], [{str(newData['datetime'].min())} - {str(newData['datetime'].max())}], {round(end_time - start_time, 2)}s")        
            ilogging.info(f"{process_id}-{process_name},{indicator.name},[{page_no}-{i}],{tickerName},{existingDataLog}, [{newData.shape[0]}-{indicatorDF_new.shape[0]}], [{str(newData['datetime'].min())} - {str(newData['datetime'].max())}], {round(end_time - start_time, 2)}s")        
        except Exception as e:
            ilogging.info(f"{process_id},{process_name},{indicator.name},{page_no},{i},{tickerName}-{e}")     
            traceback.print_exc()
            continue
        aggrigateIndicatorDF = pd.concat([aggrigateIndicatorDF, indicatorDF_new], ignore_index=True)
        #aggrigateVisualizationDF = pd.concat([aggrigateVisualizationDF, visualizationDF_new], ignore_index=True)

    #def GetFileName(config, indicatorName="base", type="data", ticker ="", slice = 0, page_no = 0):    
        
    indicatorFileName = pio.GetFileName(config, indicator.name,"ind","", 0, page_no)
    #visualizationFileName = pio.GetFileName(config, indicator.name,"viz","", 0, page_no)
    if os.path.exists(indicatorFileName):
        aggrigateIndicatorDF.to_csv(indicatorFileName,  index=False, compression=config['fileCompression'], mode='a', header=False)
    else:
        aggrigateIndicatorDF.to_csv(indicatorFileName,  index=False, compression=config['fileCompression'])
    
    #if os.path.exists(visualizationFileName):
    #    aggrigateVisualizationDF.to_csv(visualizationFileName,  index=False, compression=config['fileCompression'], mode='a', header=False)
    #else:
    #    aggrigateVisualizationDF.to_csv(visualizationFileName,  index=False, compression=config['fileCompression'])
    
    procedure_end_time = time.time()
    ilogging.info(f"{process_id}-{process_name},{indicator.name},{page_no},Total time taken: {round(procedure_end_time - procedure_start_time, 2)}s")

def start(ilogging, config):
    existingData = {}

    procedure_start_time = time.time()

    DFcollector = mp.Manager().dict()

    df = pio.ReadDataFrameFromFile(ilogging, config, indicatorName="Base", type="base", ticker ="",slice=0, tail=0)
    if df.shape[0] > 0:
        #LUD = df.groupby('ticker')['t'].max().to_dict()
        df = df.sort_values(by=['ticker', 't']).reset_index(drop=True)
        existingData = df.groupby('ticker')

    asyncio.run(FetchIndicatorDataFromPolygonAPI(ilogging, existingData))
    indicators = il.LoadIndicators(config["RootFolder"] + config["CoreIndicatorsFolder"], config["indicators"])

    if(len(pio.TickerDFDic) > 0):
        processes = []
        noOfPages = len(pio.TickerDFDic) // config["TickersPerPage"]
        if noOfPages * config["TickersPerPage"] < len(pio.TickerDFDic):
            noOfPages = noOfPages + 1
        
        ilogging.info(f"Total tickers to process: {len(pio.TickerDFDic)}")

        allTickers = pd.read_csv(config["RootFolder"] + config["MetaDataFolder"] + config['allTickerFileName'])
        allTickers = allTickers.sort_values(by='Market Capitalization', ascending=False)
        allTickers = allTickers[~allTickers['ticker'].str.contains('/')]


        try:
            for indicator in indicators:
                for i in range(noOfPages):
                    page = []
                    for j in range(config["TickersPerPage"]):
                        if (i * config["TickersPerPage"] + j) < len(pio.TickerDFDic):
                            tickerrow = allTickers.iloc[i * config["TickersPerPage"] + j]
                            if tickerrow['ticker'] in pio.TickerDFDic:
                                page.append(pio.TickerDFDic[tickerrow['ticker']] )
                                ilogging.info(f"Creating process for {indicator.name}")
                                ilogging.info(f"Page {i} has {len(page)} tickers")
                            else:
                                ilogging.info(f"Skipping {tickerrow['ticker']} as it is not in the list")
                    if len(page) > 0:
                        p = mp.Process(target=process_indicator, args=(ilogging, indicator, existingData, page, i + 1))
                        processes.append(p)
        except Exception as e:
            ilogging.info(f"Error: {str(e)}")
            traceback.print_exc()

        ilogging.info(f"Total processes to start: {len(processes)}" )

        for p in processes:
            p.start()
        
        for p in processes:
            p.join()

        for i in range(noOfPages):
            aggrigateBaseDF = pd.DataFrame()
            for j in range(config["TickersPerPage"]):
                if (i * config["TickersPerPage"] + j) < len(pio.TickerDFDic):
                    tickerrow = allTickers.iloc[i * config["TickersPerPage"] + j]
                    if tickerrow['ticker'] in pio.TickerDFDic:
                        aggrigateBaseDF = pd.concat([aggrigateBaseDF, pio.TickerDFDic[tickerrow['ticker']]], ignore_index=True)
                    else:
                        ilogging.info(f"Skipping {tickerrow['ticker']} as it is not in the list")

            baseFileName = pio.GetFileName(config, "Base","base","", 0, i + 1)
            if os.path.exists(baseFileName):
                aggrigateBaseDF.to_csv(baseFileName,  index=False, compression=config['fileCompression'], mode='a', header=False)
            else:
                aggrigateBaseDF.to_csv(baseFileName,  index=False, compression=config['fileCompression'])

        procedure_end_time = time.time()
        ilogging.info(f"Total time taken: {round(procedure_end_time - procedure_start_time, 2)}s")
    else:
        basedf = pio.ReadDataFrameFromFile(ilogging, config, indicatorName="Base", type="base", ticker ="",slice=0, tail=0)
        if basedf.shape[0] > 0:
            for indicator in indicators:
                indicatordf = pio.ReadDataFrameFromFile(ilogging, config, indicatorName=indicator.name, type="ind", ticker ="",slice=0, tail=0)
                if basedf.shape[0] == indicatordf.shape[0]:
                    ilogging.info(f"Indicator {indicator.name} is already up to date")
                else:
                    #TODO: Handle Pages
                    #TODO: Delete files if not up to date
                    basedf = basedf.sort_values(by=['ticker', 't']).reset_index(drop=True)
                    basedf['datetime'] = basedf['t'].apply(convert_timestamp)
                    existingData = basedf.groupby('ticker')
                    ticker_dfs = []
                    for ticker, group in existingData:
                        ticker_dfs.append(group.reset_index(drop=True))
                    ilogging.info(f"Indicator {indicator.name} is not up to date")
                    process_indicator(ilogging, indicator, pd.DataFrame(), ticker_dfs, 1)
                
if __name__ == "__main__":
    
    log_filename = config["RootFolder"] + config["LogFolder"] + 'log.txt'
    log_handler = logging.handlers.RotatingFileHandler(log_filename, maxBytes=1024*1024, backupCount=5)
    log_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    log_handler.setFormatter(log_formatter)

    logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logging.info("Starting the application")
    
    logging.info(f"Config: {config}")

    logging.getLogger().addHandler(log_handler)

    config["TodaysDateTime"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    #config["TodaysDateTime"] = "2024-04-11 19:11:40"
    
    #periods = ["1-week", "1-day","1-hour","15-minute"]
    periods = ["1-day"]
    config["indicators"].append("P")


    for period in periods:
        config['rangelenght'], config['rangePeriod'] = period.split('-')
        config['rangelenght'] = int(config['rangelenght'])
        try:
            if(config["generateBaseData"]):
                start(logging, config)
            if(config["generateHTMLData"]):
                df = vis.GenerateData(config, logging)
                vis.generateHTML(config, df)
            if(config["generateNewsData"]):
                for newsType in config["newsTypes"]:
                    newsDictionary = vis.GenerateNewsData(config, df, newsType)
                    vis.generateNewsHTML(config, newsDictionary, newsType)
        except Exception as e:
            print(str(e))
        traceback.print_exc()