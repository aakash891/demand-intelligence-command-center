
import numpy as np
def wape(actual, forecast):
    actual = np.array(actual)
    forecast = np.array(forecast)
    return np.sum(np.abs(actual - forecast)) / np.sum(actual)
