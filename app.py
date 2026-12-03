from pathlib import Path
import json
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from geo_pipeline import joined, data_file, validate_repository

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Beyond Invisible Trade | Bojonegoro", page_icon="◈", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>
.stApp{background:#FAF7F2}
.block-container{max-width:1700px!important;padding:0 1rem 0!important}
[data-testid="stHeader"]{background:transparent;height:0}
[data-testid="stToolbar"]{right:0}
[data-testid="stMainBlockContainer"]{padding-top:0!important}
iframe[title="streamlit.components.v1.html"]{border:0}
</style>""",unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def payload():
    k = pd.read_csv(data_file("klassen_sold_num.csv"))
    k["kuadran"] = k["kuadran"].fillna("NA")
    a = pd.read_csv(data_file("top25_domestik.csv"))
    b = pd.read_csv(data_file("top25_internasional.csv")).rename(columns={"product_type_id":"product_type"})
    records = lambda df: json.loads(df.to_json(orient="records", force_ascii=False))
    maps = {}
    for name, mode in [("nasional","Nasional"),("internasional","Internasional")]:
        g,t,kind=joined(mode,False)
        maps[name]={"geo":json.loads(g.to_json(drop_id=True)),"trends":records(t),"kind":kind}
    return {"maps":maps,"klassen":records(k),"original":{"nasional":records(a),"internasional":records(b)}}

missing = validate_repository()
if missing:
    st.error("Berkas proyek belum lengkap.")
    st.code("\n".join(missing),language="text")
    st.stop()
try:
    data=payload()
    template=(ROOT/"dashboard.html").read_text(encoding="utf-8")
    safe=json.dumps(data,ensure_ascii=False,allow_nan=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    page=template.replace("__DASHBOARD_PAYLOAD__",safe,1)
except Exception as exc:
    st.error("Dashboard tidak dapat memuat data: "+str(exc))
    st.stop()
components.html(page,height=1050,scrolling=True)
