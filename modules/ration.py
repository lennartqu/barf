import pandas as pd

CATS = {
    "Muskelfleisch": "Fleisch", "Pansen": "Fleisch", "Knochen": "Fleisch",
    "Leber": "Fleisch", "Sonstige Innereien": "Fleisch",
    "Gemüse": "Pflanzlich", "Obst": "Pflanzlich",
}

def calc_rations(weight, pct, is_welpe=False, weiche_knochen=False, fisch_fuettern=False):
    daily = weight * pct / 100
    meat_pct = 0.85 if is_welpe else 0.8
    veg_pct  = 0.15 if is_welpe else 0.2
    meat = daily * meat_pct
    veg  = daily * veg_pct

    knochen_ratio = 0.20 if weiche_knochen else 0.15
    pansen_ratio  = 0.20 - (0.05 if weiche_knochen else 0.0)

    muskelfleisch_ratio = 0.5
    fisch_ratio = 0.0
    if fisch_fuettern:
        fisch_ratio = muskelfleisch_ratio * 0.15
        muskelfleisch_ratio = muskelfleisch_ratio * 0.85

    parts = {
        "Muskelfleisch": muskelfleisch_ratio * meat,
        "Pansen": pansen_ratio * meat,
        "Knochen": knochen_ratio * meat,
        "Leber": 0.05 * meat,
        "Sonstige Innereien": 0.1 * meat,
        "Gemüse": veg * 0.75,
        "Obst": veg * 0.25,
    }

    if fisch_fuettern:
        parts["Fisch"] = fisch_ratio * meat
        CATS["Fisch"] = "Fleisch"

    df_rows = []
    meat_sum = 0
    veg_sum = 0
    for k, v in parts.items():
        if CATS[k] == "Fleisch":
            meat_sum += v
        else:
            veg_sum += v
    for k, v in parts.items():
        pct_cat = v / (meat_sum if CATS[k] == "Fleisch" else veg_sum) * 100
        df_rows.append((k, CATS[k], round(pct_cat), round(v * 1000), round(v * 7 * 1000)))

    df = pd.DataFrame(df_rows,
        columns=["Kategorie", "Typ", "Anteil (%)", "Menge/Tag (g)", "Menge/Woche (g)"])

    return daily, df

