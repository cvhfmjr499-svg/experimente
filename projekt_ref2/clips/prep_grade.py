import numpy as np
def grade(g):
    g=np.clip(g,0,1)**1.35; g=(g-0.02)/(0.95); return np.clip(g,0,1)*0.93
