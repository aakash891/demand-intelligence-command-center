
import numpy as np, pandas as pd

def safety_stock(df, lead=2, z=1.65):
    out=[]
    for (store,sku),g in df.groupby(["store","sku"]):
        std=g["sales"].std()
        ss=z*std*np.sqrt(lead)
        avg=g["sales"].mean()
        rop=avg*lead+ss
        out.append({"store":store,"sku":sku,"safety_stock":ss,"reorder_point":rop})
    return pd.DataFrame(out)
