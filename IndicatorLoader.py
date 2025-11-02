from mavi_indicators import Indicator
import os
import importlib.util

# Path to the CoreIndicator folder

def LoadIndicator(file, indicatorName: str) -> Indicator:
    # Construct the module name
    module_name = os.path.splitext(file)[0]

    # Load the module
    spec = importlib.util.spec_from_file_location(module_name, file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    # Loop through the classes in the module
    for name, obj in module.__dict__.items():
        if isinstance(obj, type) and issubclass(obj, Indicator) and obj != Indicator:
            # Create an instance of the class
            indicator = obj()
            return indicator
           


def LoadIndicators(folder, indicatorNames: list) -> list[Indicator]:
    # Loop through the files in the folder
    indicators = [None] * len(indicatorNames)
    #indicators = [len(indicatorNames)]
    for file_name in os.listdir(folder):
        if file_name.endswith(".py"):
            # Construct the module name
            module_name = os.path.splitext(file_name)[0]

            # Construct the module file path
            module_file_path = os.path.join(folder, file_name)

            # Load the module
            spec = importlib.util.spec_from_file_location(module_name, module_file_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Loop through the classes in the module
            for name, obj in module.__dict__.items():
                if isinstance(obj, type) and issubclass(obj, Indicator) and obj != Indicator:
                    # Create an instance of the class
                    indicator = obj()
                    if indicator.name in indicatorNames:
                        #indicators.append(indicator)
                        indicators[indicatorNames.index(indicator.name)] = indicator

                        print(f"Loaded indicator: {indicator.name}")
                    else:
                        print(f"Skipping indicator: {indicator.name}")  
    return indicators
