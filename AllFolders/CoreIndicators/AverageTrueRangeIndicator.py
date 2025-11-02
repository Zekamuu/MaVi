from mavi_indicators import Indicator
import pandas_ta as ta
import numpy as np

class AverageTrueRange(Indicator):
  def __init__(self):
    super().__init__("ATR")

  def lookBackPeriod(self):
    return 15

  def _CalculateATRForEachRow(self, high, low, close):
    return np.maximum(high - low, np.maximum(abs(high - close), abs(low - close)))

  def GenerateIndicator(self, df, rdf):
    rdf['atr'] = df.apply(lambda row: self._CalculateATRForEachRow(row['h'], row['l'], row['c']), axis=1)
    rdf['atrema'] = rdf['atr'].rolling(14).mean().round(2)
    rdf['CMinus200ATR'] = df["c"].shift(1) - (2.0 * rdf['atrema'])
    rdf['CMinus175ATR'] = df["c"].shift(1) - (1.75 * rdf['atrema'])
    rdf['CMinus150ATR'] = df["c"].shift(1) - (1.50 * rdf['atrema'])
    rdf['CMinus125ATR'] = df["c"].shift(1) - (1.25 * rdf['atrema'])
    rdf['CMinus100ATR'] = df["c"].shift(1) - rdf['atrema']
    rdf['CMinus75ATR'] = df["c"].shift(1) - (0.75 * rdf['atrema'])
    rdf['CMinus50ATR'] = df["c"].shift(1) - (0.5 * rdf['atrema'])
    rdf['CMinus25ATR'] = df["c"].shift(1) - (0.25 * rdf['atrema'])   
    rdf['CPlus25ATR'] = df["c"].shift(1) + (0.25 * rdf['atrema'])
    rdf['CPlus50ATR'] = df["c"].shift(1) + (0.5 * rdf['atrema'])
    rdf['CPlus75ATR'] = df["c"].shift(1) + (0.75 * rdf['atrema'])
    rdf['CPlus100ATR'] = df["c"].shift(1) + rdf['atrema']
    rdf['CPlus125ATR'] = df["c"].shift(1) + (1.25 * rdf['atrema'])
    rdf['CPlus150ATR'] = df["c"].shift(1) + (1.50 * rdf['atrema'])
    rdf['CPlus175ATR'] = df["c"].shift(1) + (1.75 * rdf['atrema'])
    rdf['CPlus200TR'] = df["c"].shift(1) + (2.0 * rdf['atrema'])
    rdf['Volatality'] = (rdf['atrema'] / df["c"]).round(2)  * 100


  def VisualizeData(self):
    self.plotProximityCrossOver('c', 'CMinus200ATR')
    self.plotProximityCrossOver('c', 'CMinus175ATR')
    self.plotProximityCrossOver('c', 'CMinus150ATR')
    self.plotProximityCrossOver('c', 'CMinus125ATR')
    self.plotProximityCrossOver('c', 'CMinus100ATR')
    self.plotProximityCrossOver('c', 'CMinus75ATR')
    self.plotProximityCrossOver('c', 'CMinus50ATR')
    self.plotProximityCrossOver('c', 'CMinus25ATR')
    self.plotEnd()
    self.plotProximityCrossOver('c', 'CPlus25ATR')
    self.plotProximityCrossOver('c', 'CPlus50ATR')
    self.plotProximityCrossOver('c', 'CPlus75ATR')
    self.plotProximityCrossOver('c', 'CPlus100ATR')
    self.plotProximityCrossOver('c', 'CPlus125ATR')
    self.plotProximityCrossOver('c', 'CPlus150ATR')
    self.plotProximityCrossOver('c', 'CPlus175ATR')
    self.plotProximityCrossOver('c', 'CPlus200TR')

    self.plotText('Volatality')