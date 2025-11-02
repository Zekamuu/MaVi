from mavi_indicators import Indicator
import pandas_ta as ta

class MovingAverage(Indicator):
  def __init__(self):
    super().__init__("MA")

  def lookBackPeriod(self):
    return 56

  
#df.ta.sma
  def GenerateIndicator(self, df, rdf):

    rdf['ma5'] = ta.ema(df['c'], length=5, offset=None, append=False)
    rdf['ma10'] = ta.ema(df['c'], length=10, offset=None, append=False)
    rdf['ma15'] = ta.ema(df['c'], length=15, offset=None, append=False)
    rdf['ma20'] = ta.ema(df['c'], length=20, offset=None, append=False)
    rdf['ma25'] = ta.ema(df['c'], length=25, offset=None, append=False)
    rdf['ma30'] = ta.ema(df['c'], length=30, offset=None, append=False)
    rdf['ma35'] = ta.ema(df['c'], length=35, offset=None, append=False)
    rdf['ma40'] = ta.ema(df['c'], length=40, offset=None, append=False)
    rdf['ma45'] = ta.ema(df['c'], length=45, offset=None, append=False)
    rdf['ma50'] = ta.ema(df['c'], length=50, offset=None, append=False)
    rdf['ma55'] = ta.ema(df['c'], length=55, offset=None, append=False)

  def VisualizeData(self):

    self.plotProximityCrossOver('c','ma5')
    self.plotProximityCrossOver('c','ma10')
    self.plotProximityCrossOver('c','ma15')
    self.plotProximityCrossOver('c','ma20')
    self.plotProximityCrossOver('c','ma25')
    self.plotProximityCrossOver('c','ma30')
    self.plotProximityCrossOver('c','ma35')
    self.plotProximityCrossOver('c','ma40')
    self.plotProximityCrossOver('c','ma45')
    self.plotProximityCrossOver('c','ma50')
    self.plotProximityCrossOver('c','ma55')

    self.plotEnd()

    self.plotAbsoluteCrossOver('ma5','ma10')
    self.plotAbsoluteCrossOver('ma10','ma15')
    self.plotAbsoluteCrossOver('ma15','ma20')
    self.plotAbsoluteCrossOver('ma20','ma25')
    self.plotAbsoluteCrossOver('ma25','ma30')
    self.plotAbsoluteCrossOver('ma30','ma35')
    self.plotAbsoluteCrossOver('ma35','ma40')
    self.plotAbsoluteCrossOver('ma40','ma45')
    self.plotAbsoluteCrossOver('ma45','ma50')
    self.plotAbsoluteCrossOver('ma50','ma55')

    # self.plotEnd()

    # self.plotProximity('ma20','ma25')
    # self.plotProximity('ma25','ma30')
    # self.plotProximity('ma30','ma35')
    # self.plotProximity('ma35','ma40')
    # self.plotProximity('ma40','ma45')
    # self.plotProximity('ma45','ma50')
    # self.plotProximity('ma50','ma55')