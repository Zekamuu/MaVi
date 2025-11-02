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

"dayslength":{"day":365, "hour":2, "minute":1, "week":2000},
"maxTickers":500,
"TickersPerPage":500,
"regularHoursOnly":True,
"allTickerFileName":'america_2024-02-15_3c915.csv',
"indicators":[ "LTF"],
"proximityFactor":0.2,
"MultiProcessing":True,
#"sortindicator":"ATR",
#"sortcolumn":"(ATR)Volatality",
#"filtercolumn":"(ATR)Volatality",
"sortindicator":"LTF",
"sortcolumn":"ratio",
"filtercolumn":"ratio",
"sortasc":False,
"filteroperation":">",
"filtervalue":0,

"slice":1,
"positions":['ADBE', 'ABBV', 'MCD','XOM', 'AMZN','GOOG', 'DIS', 'AMD'],
"generateBaseData":True,
"generateHTMLData":True,
"generateNewsData":False,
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
            toDate =  datetime.strptime(config['TodaysDateTime'], "%Y-%m-%d %H:%M:%S")
            toDateAsNum = int(toDate.timestamp() * 1000)
            timedeltadays = timedelta(days=14)
            td = timedelta(days=timedeltadays.days)
            fromDate = toDate - td
            fromDateAsNum = int(fromDate.timestamp() * 1000)

            task = asyncio.ensure_future(pio.GetTickerHistory(ilogging, session, allTickersrow['ticker'], 1000, str(config['rangelenght']), config['rangePeriod'], str(fromDateAsNum), str(toDateAsNum)))
            tasks.append(task)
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
    aggrigateVisualizationDF = pd.DataFrame()

    for newData in part_dict:
        try:
            start_time = time.time()
            tickerName = newData.head(1)['ticker'][0]
            i = i + 1
            existingDataLog = "[0-0]"
            newData = newData[newData["RegularTime"] == True]
            indicatorDF_new = indicator.GeneratePivotIndicatorInternal(newData)
            visualizationDF_new = indicator.VisualizePivotDataInternal(indicatorDF_new, vis.HTMLVisualizer())    
            end_time = time.time()
            #ilogging.info(f"{process_id}-{process_name},{indicator.name},[{page_no}-{i}],{tickerName},{existingDataLog}, [{newData.shape[0]}-{indicatorDF_new.shape[0]}-{visualizationDF_new.shape[0]}], [{str(newData['datetime'].min())} - {str(newData['datetime'].max())}], {round(end_time - start_time, 2)}s")        
            ilogging.info(f"{process_id}-{process_name},{indicator.name},[{page_no}-{i}],{tickerName},{existingDataLog}, [{newData.shape[0]}-{indicatorDF_new.shape[0]}], [{str(newData['datetime'].min())} - {str(newData['datetime'].max())}], {round(end_time - start_time, 2)}s")        
        except Exception as e:
            ilogging.info(f"{process_id},{process_name},{indicator.name},{page_no},{i},{tickerName}-{e}")     
            traceback.print_exc()
            continue
        aggrigateIndicatorDF = pd.concat([aggrigateIndicatorDF, indicatorDF_new])
        aggrigateVisualizationDF = pd.concat([aggrigateVisualizationDF, visualizationDF_new])

       
    indicatorFileName = pio.GetFileName(config, indicator.name,"ind","", 0, page_no)
    visualizationFileName = pio.GetFileName(config, indicator.name,"viz","", 0, page_no)
    if os.path.exists(indicatorFileName):
        aggrigateIndicatorDF.to_csv(indicatorFileName,  index=False, compression=config['fileCompression'], mode='a', header=False)
    else:
        aggrigateIndicatorDF.to_csv(indicatorFileName,  index=False, compression=config['fileCompression'])
    
    aggrigateVisualizationDF = aggrigateVisualizationDF.groupby('ticker').tail(config["slice"])

    vis.generateHTML(config, aggrigateVisualizationDF)

    procedure_end_time = time.time()
    ilogging.info(f"{process_id}-{process_name},{indicator.name},{page_no},Total time taken: {round(procedure_end_time - procedure_start_time, 2)}s")

def start(ilogging, config):

    procedure_start_time = time.time()

    DFcollector = mp.Manager().dict()


    asyncio.run(FetchIndicatorDataFromPolygonAPI(ilogging, pd.DataFrame()))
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
                        p = mp.Process(target=process_indicator, args=(ilogging, indicator, pd.DataFrame(), page, i + 1))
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

        procedure_end_time = time.time()
        ilogging.info(f"Total time taken: {round(procedure_end_time - procedure_start_time, 2)}s")
    
                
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
    periods = ["5-minute", "10-minute", "15-minute", "30-minute", "1-hour"]
    #periods = ["30-minute"]


    for period in periods:
        config['rangelenght'], config['rangePeriod'] = period.split('-')
        config['rangelenght'] = int(config['rangelenght'])
        try:
            if(config["generateBaseData"]):
                start(logging, config)
            # if(config["generateHTMLData"]):
            #     df = vis.GenerateData(config, logging)
            #     vis.generateHTML(config, df)
            if(config["generateNewsData"]):
                for newsType in config["newsTypes"]:
                    newsDictionary = vis.GenerateNewsData(config, df, newsType)
                    vis.generateNewsHTML(config, newsDictionary, newsType)
        except Exception as e:
            print(str(e))
        traceback.print_exc()