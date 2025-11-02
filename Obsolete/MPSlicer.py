# import pandas as pd
# import PolygonIO as pio
# import os
# import multiprocessing

# class Slice:
#   #mpDataFrames = multiprocessing.Manager().dict()
#   mpDataFrames = {}
#   def __init__(self):
#     Slice.mpDataFrames = {"ind0": pd.DataFrame(), "viz0": pd.DataFrame(), "base0": pd.DataFrame(), "ind1": pd.DataFrame(), "viz1": pd.DataFrame(), "viz5": pd.DataFrame(), "viz10": pd.DataFrame(), "viz15": pd.DataFrame()}  
#   def __get__(self,lookbackPeriod):
#     return Slice.mpDataFrames[lookbackPeriod]

#   def Get(self, lookbackPeriod):
#     return Slice.mpDataFrames[lookbackPeriod]

#   def GetAll(self):
#     return Slice.mpDataFrames

#   def Add(self, lookbackPeriod, df):
#     Slice.mpDataFrames[lookbackPeriod] = pd.concat([Slice.mpDataFrames[lookbackPeriod], df], ignore_index=True)

# class MPSlicer:
#   def __init__(self, indicators):
#     self.slices = {}
#     self.slices["Base"] = Slice()
#     for indicator in indicators:
#       #print(f"creating slice for {indicator.name}")
#       self.slices[indicator.name] = Slice()

#   def HowMany(self):
#     print("There are " + str(len(self.slices.items())) + " slices")

#   def SliceAndAddBase(self, base):
#     self._Add("Base", "base0",  base)

#   def SliceAndAddIndicators(self, indicatorName, ind, viz):
#       self._Add(indicatorName, "ind0",  ind)
#       self._Add(indicatorName, "viz0",  viz)
#       self._Add(indicatorName, "ind1",  ind.tail(1))
#       self._Add(indicatorName, "viz1",  viz.tail(1))
#       self._Add(indicatorName, "viz5",  viz.tail(5))
#       self._Add(indicatorName, "viz10",  viz.tail(10))
#       self._Add(indicatorName, "viz15",  viz.tail(15))

#   def _Add(self, indicator, lookbackPeriod, df):
#     self.slices[indicator].Add(lookbackPeriod, df)

#   def printAll(self):
#     for sk,sv in self.slices.items():
#       print("Printing " + sk)
#       for dk, dv in sv.GetAll().items():
#         print("Printing " + dk)
#         print(dv.head(15))
#         print("\n\n")
#       print("---------------")

#   def WriteIndicatorSlicesToFile(self, config, indicatorName, page_no = 0): 
#     if(indicatorName == "Base"):
#       MP_Slicer_WriteToFile(self, config, "base", indicatorName, 0, "ind", page_no)
#     else:
#       MP_Slicer_WriteToFile(self, config, "ind", indicatorName, 0, "ind", page_no)
#       MP_Slicer_WriteToFile(self, config, "viz", indicatorName, 0, "viz", page_no)
#       #MP_Slicer_WriteToFile(self, config, "base", indicatorName, 0, "base")
#       #MP_Slicer_WriteToFile(self, config, "ind", indicatorName, 1, "ind", page_no)
#       #MP_Slicer_WriteToFile(self, config, "viz", indicatorName, 1, "viz",page_no)
#       #MP_Slicer_WriteToFile(self, config, "viz", indicatorName, 5, "viz", page_no)
#       #MP_Slicer_WriteToFile(self, config, "viz", indicatorName, 10, "viz", page_no)
#       #MP_Slicer_WriteToFile(self, config, "viz", indicatorName, 15, "viz", page_no)

# def MP_Slicer_WriteToFile(self, config, type,indicatorName,  slice, fileName, page_no):
#   file = pio.GetFileName(config, indicatorName,type,"", slice, page_no)
#   if os.path.exists(file):
#     iheader = False
#     imode = "a"
#   else:
#     iheader = True
#     imode = "w"

#   if slice > 0:
#     imode = "w"

#   if type == "ind" and slice == 1:
#     df = self.slices[indicatorName].Get("ind1")
#     df.to_csv(file, index=False, header=iheader, mode=imode)

#   elif type == "viz" and slice == 0:
#     df = self.slices[indicatorName].Get("viz0")
#     df.to_csv(file, index=False, header=iheader, mode=imode)
#   elif type == "ind" and slice == 0: 
#     df = self.slices[indicatorName].Get("ind0")
#     df.to_csv(file, index=False, header=iheader, mode=imode)
#   elif type == "base" and slice == 0:
#     df = self.slices[indicatorName].Get("base0")
#     df.to_csv(file, index=False, header=iheader, mode=imode)

#   elif type == "viz" and slice == 1:
#     df = self.slices[indicatorName].Get("viz1")
#     df.to_csv(file, index=False, header=iheader, mode=imode)
#   elif type == "viz" and slice == 5: 
#     df = self.slices[indicatorName].Get("viz5")
#     df.to_csv(file, index=False, header=iheader, mode=imode)
#   elif type == "viz" and slice == 10:
#     df = self.slices[indicatorName].Get("viz10")
#     df.to_csv(file, index=False, header=iheader, mode=imode)
#   elif type == "viz" and slice == 15:
#     df = self.slices[indicatorName].Get("viz15")
#     df.to_csv(file, index=False, header=iheader, mode=imode)
#   else:
#     raise Exception("Invalid type or slice")  

  