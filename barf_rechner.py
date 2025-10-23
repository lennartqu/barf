import streamlit as st
from modules import ui, ration, supplements, profile, growth, tooltip
import pandas as pd

# --- inputs ----------------------------------------------------------
weight, pct, is_welpe, weiche_knochen, fisch_fuettern = ui.dog_inputs()
# --- calculate rations -----------------------------------------------
daily_kg, ration_df = ration.calc_rations(weight, pct, is_welpe, weiche_knochen, fisch_fuettern)


ui.show_ration_table(ration_df)
st.write(f"**Gesamt:** {daily_kg:.3f} kg/Tag | {daily_kg*7:.2f} kg/Woche")

# ---  supplements  --------------------------------------------------
supp_table = supplements.build_timetable(daily_kg)   # pass kg/day
info_html = (
    "<b>Umrechnungen</b><br>"
    "• 1 TL = 5 ml oder 3 g<br>"
    "• 1 EL = 15 ml oder 9 g<br><br>"
    "<b>Verhältnis Omega-3-Öle</b><br>"
    "• Leinöl = 20 %<br>"
    "• Lachsöl = 80 %"
)
tooltip.show_tooltip("Supplement-Wochenplan", info_html)
st.table(supp_table)
# --- profile & growth -----------------------------------------------
st.sidebar.header("Profil & Wachstum")
profiles=[p.replace(".json","") for p in profile.os.listdir("profile") if p.endswith(".json")]
sel=st.sidebar.selectbox("Profil",profiles+["neu"])
if sel=="neu": sel=st.sidebar.text_input("Neuer Name","hund")
prof=profile.load_profile(sel)

d=st.sidebar.date_input("Datum"); kg=st.sidebar.number_input("Gewicht",0.1)
if st.sidebar.button("Speichern"): profile.save_weight(prof,d,kg,sel)

df_w=profile.weight_df(prof)
fig=growth.growth_plot(df_w,prof["zielgewicht"])
st.pyplot(fig)
if not df_w.empty: st.dataframe(df_w[["Datum","Gewicht"]])

"""
Gemüsemix:
- immer mindestens 3 Sorten
- mindestens 1 Blattgemüse
- mindestens 1 Wurzelgemüse
- Leinsamen oder Chiasamen als Ballaststoffquelle
- Knoblauch: pro 250g 1x Knoblauch
- Kräuter zur Dauergabe: Petersilie, Brennnessel, Löwenzahn, Minze, Klee, Rosmanrin, Kresse, Dill
- Paranuss, Kokosnuss, Kürbiskerne, Haselnüsse, Mandeln (1% der Futtermenge)

Roadmap:
- [ ] add shopping list calculator
- [ ] add vegetable mix receipe generator
"""