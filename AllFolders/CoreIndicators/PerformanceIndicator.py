from mavi_indicators import Indicator
import pandas_ta as ta

class Performance(Indicator):
  def __init__(self):
    super().__init__("Perf")
  def lookBackPeriod(self):
    return 361

  def GenerateIndicator(self, df, rdf):
    # rdf['1pc'] = df['c'] - df['c'].shift(1)
    # rdf['2pc'] = df['c'] - df['c'].shift(2) 
    # rdf['3pc'] = df['c'] - df['c'].shift(3)
    # rdf['4pc'] = df['c'] - df['c'].shift(4)
    # rdf['5pc'] = df['c'] - df['c'].shift(5)
    # rdf['6pc'] = df['c'] - df['c'].shift(6)
    # rdf['7pc'] = df['c'] - df['c'].shift(7)

    rdf['1bk'] = df['c'] - df['c'].shift(1)
    rdf['2bk'] = df['c'].shift(1) - df['c'].shift(2) 
    rdf['3bk'] = df['c'].shift(2) - df['c'].shift(3)
    rdf['4bk'] = df['c'].shift(3) - df['c'].shift(4)
    rdf['5bk'] = df['c'].shift(4) - df['c'].shift(5)
    rdf['6bk'] = df['c'].shift(5) - df['c'].shift(6)
    rdf['7bk'] = df['c'].shift(6) - df['c'].shift(7)
    rdf['8bk'] = df['c'].shift(7) - df['c'].shift(8)
    rdf['9bk'] = df['c'].shift(8) - df['c'].shift(9)
    rdf['10bk'] = df['c'].shift(9) - df['c'].shift(10)
    rdf['11bk'] = df['c'].shift(10) - df['c'].shift(11)
    rdf['12bk'] = df['c'].shift(11) - df['c'].shift(12)
    rdf['13bk'] = df['c'].shift(12) - df['c'].shift(13)
    rdf['14bk'] = df['c'].shift(13) - df['c'].shift(14)
    rdf['15bk'] = df['c'].shift(14) - df['c'].shift(15)

  def VisualizeData(self):
    self.plotDirection('1bk')
    self.plotDirection('2bk')
    self.plotDirection('3bk')
    self.plotDirection('4bk')
    self.plotDirection('5bk')
    self.plotDirection('6bk')
    self.plotDirection('7bk')
    self.plotDirection('8bk')
    self.plotDirection('9bk')
    self.plotDirection('10bk')
    self.plotDirection('11bk')
    self.plotDirection('12bk')
    self.plotDirection('13bk')
    self.plotDirection('14bk')
    self.plotDirection('15bk')