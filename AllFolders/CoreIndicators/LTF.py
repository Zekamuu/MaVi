from mavi_indicators import Indicator
import pandas as pd

class LTF(Indicator):
  def __init__(self):
    super().__init__("LTF")
    self.TransposedIndicator = True

  def lookBackPeriod(self):
    return 0

  def GenerateIndicator(self, df, rdf):

    #df['avg'] = (df['h'] + df['l'] + df['c']) / 3
    #df['change'] = df['avg'].pct_change() * 100
    
    df['avg'] = (df['h'] + df['l'] + df['c']) / 3
    df['change'] = df['avg'].pct_change() * 100

    df['avg_volume'] = df.groupby('time')['v'].transform('mean')
    df['avg_change'] = df.groupby('time')['change'].transform('mean')

    df['per_change'] = (df['change'] / df['avg_change']) * 100
    df['per_vol'] = (df['v'] / df['avg_volume']) * 100
    
    df = df[df['date'] == pd.to_datetime('today').date()]
   # df['vpa'] = df.apply(lambda row: _CalculateVPA(row), axis=1)
    

    ch = df.pivot(index='date', columns='time', values=['per_change', 'per_vol'])


    for col in ch.columns:
      if col == 'ticker' or col == 't' or col == 'c': 
        rdf[col] = ch[col]
      else:
        
        rdf[col] = ch[col]



    

  def VisualizeData(self):

    for col in self.S_DF.columns:
      # if col != 'ticker' or col != 't' or col != 'c':
      #   self.plotDirection(col.replace('(LTF)', ''))
      if '(LTF)' in col and 'per_change' in col and 'ratio' not in col:
        self.plotVPA(str(col), col.replace('per_change', 'per_vol'))
      elif 'ratio' in col:
        self.plotText(col.replace('(LTF)', ''))
    



   