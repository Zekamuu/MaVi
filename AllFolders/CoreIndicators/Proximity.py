from mavi_indicators import Indicator
import pandas_ta as ta
import numpy as np

class Proximity(Indicator):
  def __init__(self):
    super().__init__("P")

  def lookBackPeriod(self):
    return 15

  def _CalculateATRForEachRow(self, high, low, close):
    return (np.maximum(high - low, np.maximum(abs(high - close), abs(low - close)))).round(2)

  def GenerateIndicator(self, df, rdf):
    rdf['atr'] = df.apply(lambda row: self._CalculateATRForEachRow(row['h'], row['l'], row['c']), axis=1)
    rdf['atrema'] = rdf['atr'].rolling(14).mean().round(2)

  def VisualizeData(self):
    pass