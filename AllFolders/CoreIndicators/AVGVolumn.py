from mavi_indicators import Indicator

class AvgVolumn(Indicator):
  def __init__(self):
    super().__init__("AvgVolumn")

  def lookBackPeriod(self):
    return 20

  def GenerateIndicator(self, df, rdf):
   
    rdf['vavg'] = df['v'].rolling(window=20).mean()
    rdf['gap'] = (df['v'] - rdf['vavg']) / rdf['vavg'] * 100
 

    rdf['g1p'] = (rdf['gap'] > 10).astype(int)
    rdf['g2p'] = (rdf['gap'] > 20).astype(int)
    rdf['g3p'] = (rdf['gap'] > 30).astype(int)
    rdf['g4p'] = (rdf['gap'] > 40).astype(int)
    rdf['g5p'] = (rdf['gap'] > 50).astype(int)


    rdf['g1m'] = (rdf['gap'] < -10).astype(int).apply(lambda x: -1 if x else 0)
    rdf['g2m'] = (rdf['gap'] < -20).astype(int).apply(lambda x: -1 if x else 0)
    rdf['g3m'] = (rdf['gap'] < -30).astype(int).apply(lambda x: -1 if x else 0)
    rdf['g4m'] = (rdf['gap'] < -40).astype(int).apply(lambda x: -1 if x else 0)
    rdf['g5m'] = (rdf['gap'] < -50).astype(int).apply(lambda x: -1 if x else 0)


   
    

  def VisualizeData(self):
    self.plotDirection('g5m')
    self.plotDirection('g4m')
    self.plotDirection('g3m')
    self.plotDirection('g2m')
    self.plotDirection('g1m')
    self.plotDirection('g1p')
    self.plotDirection('g2p')
    self.plotDirection('g3p')
    self.plotDirection('g4p')
    self.plotDirection('g5p')





   