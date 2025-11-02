from mavi_indicators import Indicator

class Range(Indicator):
  def __init__(self):
    super().__init__("Range")

  def lookBackPeriod(self):
    return 361

  def GenerateIndicator(self, df, rdf):
    # rdf['20max'] = df['h'].rolling(20).max()
    # rdf['20min'] = df['l'].rolling(20).min()
    # rdf['40max'] = df['h'].rolling(20*2).max()
    # rdf['40min'] = df['l'].rolling(20*2).min()
    # rdf['60max'] = df['h'].rolling(20*3).max()
    # rdf['60min'] = df['l'].rolling(20*3).min()
    # rdf['80max'] = df['h'].rolling(20*4).max()
    # rdf['80min'] = df['l'].rolling(20*4).min()
    # rdf['100max'] = df['h'].rolling(20*5).max()
    # rdf['100min'] = df['l'].rolling(20*5).min()
    
    # rdf['30mx'] = df['h'].rolling(10).max()
    # rdf['30mn'] = df['l'].rolling(10).min()
    # rdf['30-20'] = rdf['30mn'] + (0.2 * (rdf['30mx'] - rdf['30mn']))
    # rdf['30-40'] = rdf['30mn'] + (0.4 * (rdf['30mx'] - rdf['30mn']))
    # rdf['30-60'] = rdf['30mn'] + (0.6 * (rdf['30mx'] - rdf['30mn']))
    # rdf['30-80'] = rdf['30mn'] + (0.8 * (rdf['30mx'] - rdf['30mn']))
    # rdf['60mx'] = df['h'].rolling(20).max()
    # rdf['60mn'] = df['l'].rolling(20).min()
    # rdf['60-20'] = rdf['60mn'] + (0.2 * (rdf['60mx'] - rdf['60mn']))
    # rdf['60-40'] = rdf['60mn'] + (0.4 * (rdf['60mx'] - rdf['60mn']))
    # rdf['60-60'] = rdf['60mn'] + (0.6 * (rdf['60mx'] - rdf['60mn']))
    # rdf['60-80'] = rdf['60mn'] + (0.8 * (rdf['60mx'] - rdf['60mn']))
    # rdf['90mx'] = df['h'].rolling(30).max()
    # rdf['90mn'] = df['l'].rolling(30).min()
    # rdf['90-20'] = rdf['90mn'] + (0.2 * (rdf['90mx'] - rdf['90mn']))
    # rdf['90-40'] = rdf['90mn'] + (0.4 * (rdf['90mx'] - rdf['90mn']))
    # rdf['90-60'] = rdf['90mn'] + (0.6 * (rdf['90mx'] - rdf['90mn']))
    # rdf['90-80'] = rdf['90mn'] + (0.8 * (rdf['90mx'] - rdf['90mn']))
    rdf['refc'] = df['c'].shift(20)
    rdf['p2p'] = rdf['refc'] + (rdf['refc'] * 0.02)
    rdf['p4p'] = rdf['refc'] + (rdf['refc'] * 0.04)
    rdf['p6p'] = rdf['refc'] + (rdf['refc'] * 0.06)
    rdf['p8p'] = rdf['refc'] + (rdf['refc'] * 0.08)
    rdf['p10p'] = rdf['refc'] + (rdf['refc'] * 0.1)
    rdf['m2p'] = rdf['refc'] - (rdf['refc'] * 0.02)
    rdf['m4p'] = rdf['refc'] - (rdf['refc'] * 0.04)
    rdf['m6p'] = rdf['refc'] - (rdf['refc'] * 0.06)
    rdf['m8p'] = rdf['refc'] - (rdf['refc'] * 0.08)
    rdf['m10p'] = rdf['refc'] - (rdf['refc'] * 0.1)
    

  def VisualizeData(self):
    self.plotProximityCrossOver('c', 'm10p')
    self.plotProximityCrossOver('c', 'm8p')
    self.plotProximityCrossOver('c', 'm6p')
    self.plotProximityCrossOver('c', 'm4p')
    self.plotProximityCrossOver('c', 'm2p')
    self.plotProximityCrossOver('c', 'm2p')
    self.plotProximityCrossOver('c', 'refc')
    self.plotProximityCrossOver('c', 'p2p')
    self.plotProximityCrossOver('c', 'p4p')
    self.plotProximityCrossOver('c', 'p6p')
    self.plotProximityCrossOver('c', 'p8p')
    self.plotProximityCrossOver('c', 'p10p')





   