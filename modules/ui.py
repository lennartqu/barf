import streamlit as st
import pandas as pd

def dog_inputs():
    st.sidebar.header("Grunddaten")
    weight = st.sidebar.number_input("Gewicht (kg)", 1.0, step=0.5)
    pct = st.sidebar.number_input("% vom KG / Tag", 1.0, 6.0, 3.0, 0.5)
    
    is_welpe = st.sidebar.checkbox("Welpe (85/15 Mischung)")
    weiche_knochen = st.sidebar.checkbox("Weiche Knochen (20% Knochen / 15% Pansen)")
    fisch_fuettern = st.sidebar.checkbox("Fisch füttern (15% des Muskelfleischs)")

    return weight, pct, is_welpe, weiche_knochen, fisch_fuettern

def _format_totals_block(df_part: pd.DataFrame, label: str) -> pd.DataFrame:
    total_row = pd.DataFrame([{
        "Kategorie"       : f"**{label} (gesamt)**",
        "Anteil (%)"      : "",
        "Menge/Tag (g)"   : df_part["Menge/Tag (g)"].sum(),
        "Menge/Woche (g)" : df_part["Menge/Woche (g)"].sum(),
    }])
    # drop the now-useless Typ column
    content = df_part.drop(columns=["Typ"])
    return pd.concat([total_row, content])

def show_ration_table(raw_df: pd.DataFrame) -> None:
    """Render Fleisch + Pflanzlich sections with totals."""
    fleisch_df     = raw_df[raw_df["Typ"] == "Fleisch"].copy()
    pflanzlich_df  = raw_df[raw_df["Typ"] == "Pflanzlich"].copy()

    block_fleisch   = _format_totals_block(fleisch_df, "Fleisch")
    block_pflanzlich= _format_totals_block(pflanzlich_df, "Pflanzlich")

    # blank separator row
    blank = pd.DataFrame([{"Kategorie":"", "Anteil (%)":"","Menge/Tag (g)":"","Menge/Woche (g)":""}])

    pretty = pd.concat([block_fleisch, blank, block_pflanzlich])
    pretty = pretty.fillna("")

    st.subheader("Tages- und Wochenübersicht")
    st.table(pretty.set_index("Kategorie"))

def show_supplement(df, total_ml, total_tl):
    st.subheader("Supplements-Wochenplan")
    st.table(df.set_index("Wochentag"))
    st.markdown(f"**Gesamt:** {total_ml:.1f} ml ≈ {total_tl:.1f} TL/Woche")
