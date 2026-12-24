import numpy as np
from scipy.signal import lfilter
SR=44100
def loud(x): # what the ear takes from the first 400 ms
    b=[1.5308,-2.6507,1.1690]; a=[1,-1.6636,.7125]; y=lfilter(b,a,x,axis=0); y=lfilter([1,-2,1],[1,-1.98918,.98920],y,axis=0); return float(np.sqrt((y[:int(.4*SR)]**2).sum(1).mean()/2))
