from mavi_indicators import Indicator

class Gap(Indicator):
  def __init__(self):
    super().__init__("Gap")

  def lookBackPeriod(self):
    return 2

  def GenerateIndicator(self, df, rdf):
   
    

    rdf['pc'] = df['c'].shift(1)
    rdf['gap'] = (df['o'] - rdf['pc']) / rdf['pc'] * 100
 


    rdf['g1p'] = (rdf['gap'] > 1).astype(int)
    rdf['g2p'] = (rdf['gap'] > 2).astype(int)
    rdf['g3p'] = (rdf['gap'] > 3).astype(int)
    rdf['g4p'] = (rdf['gap'] > 4).astype(int)
    rdf['g5p'] = (rdf['gap'] > 5).astype(int)


    rdf['g1m'] = (rdf['gap'] < -1).astype(int).apply(lambda x: -1 if x else 0)
    rdf['g2m'] = (rdf['gap'] < -2).astype(int).apply(lambda x: -1 if x else 0)
    rdf['g3m'] = (rdf['gap'] < -3).astype(int).apply(lambda x: -1 if x else 0)
    rdf['g4m'] = (rdf['gap'] < -4).astype(int).apply(lambda x: -1 if x else 0)
    rdf['g5m'] = (rdf['gap'] < -5).astype(int).apply(lambda x: -1 if x else 0)


   
    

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





   