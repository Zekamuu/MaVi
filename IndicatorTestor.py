import mavi_indicators as ind
import Visualizer as vis
ind.PivorPoints("PP").TestIndicator("TSLA", "2024-01-01","2024-03-31" , 1, "day", vis.HTMLVisualizer)
