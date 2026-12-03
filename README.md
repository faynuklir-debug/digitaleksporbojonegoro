# Beyond Invisible Trade — Bojonegoro

Policy Geo-Dashboard for cross-market product intelligence, Google Trends and modified Klassen typology based on sold_num (actual + OLS estimates).

## Streamlit Cloud
- Repository: faynuklir-debug/digitaleksporbojonegoro
- Branch: main
- Main file: app.py
- Recommended Python: 3.12
- Install: `pip install -r requirements.txt`
- Local run: `streamlit run app.py`

## Required layout
```
app.py
visuals.py
geo_pipeline.py
requirements.txt
.streamlit/config.toml
data/
  klassen_sold_num.csv
  top25_domestik.csv
  top25_internasional.csv
  trends_id.csv
  trends_world.csv
  geo/
    indonesia_adm1.geojson
    naturalearth/
      naturalearth_lowres.shp
      naturalearth_lowres.shx
      naturalearth_lowres.dbf
      naturalearth_lowres.prj
      naturalearth_lowres.cpg
```

Paths are resolved relative to the source files, not the process working directory. Flat uploads at repository root are also supported as a fallback. Keep shapefile sidecars together. Existing joined GeoJSON and audit CSVs remain available; the app computes joins from the supplied boundaries.

## Interpretation
Google Trends is relative search interest in “bojonegoro”, not transaction volume. The product and Klassen panels use the original supplied data, including unvalidated cross-platform OLS estimates. No datasets or classification thresholds are modified by path fixes.
