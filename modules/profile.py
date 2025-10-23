import json, os
from datetime import date
import pandas as pd

PROFILE_DIR="profile"; os.makedirs(PROFILE_DIR, exist_ok=True)

def load_profile(name):
    p=f"{PROFILE_DIR}/{name}.json"
    if os.path.exists(p): return json.load(open(p))
    return {"zielgewicht":30.0,"geburt":str(date.today()),"gewichte":{}}

def save_weight(prof, day, kg, name):
    prof["gewichte"][str(day)]=kg
    json.dump(prof, open(f"{PROFILE_DIR}/{name}.json","w"), indent=2)

def weight_df(prof):
    if not prof["gewichte"]: return pd.DataFrame(columns=["Datum","Gewicht"])
    items=[(pd.to_datetime(k),v) for k,v in prof["gewichte"].items()]
    df=pd.DataFrame(sorted(items),columns=["Datum","Gewicht"])
    df["Woche"]=((df.Datum-pd.to_datetime(prof["geburt"])).dt.days/7).round(1)
    return df
