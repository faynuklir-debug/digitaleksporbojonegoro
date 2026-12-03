"""Join Google Trends to real boundaries. Offline fallback uses labelled approximate reference points."""
from pathlib import Path
import json, re, unicodedata, argparse
import pandas as pd
import geopandas as gpd
import requests

ROOT = Path(__file__).resolve().parent
DATA = ROOT/'data'; GEO=DATA/'geo'

def resolve_file(name):
    """Use canonical layout first, then support flat uploads from GitHub UI."""
    relative = Path(name)
    candidates = [ROOT / relative, DATA / relative, GEO / relative,
                  ROOT / relative.name]
    for path in dict.fromkeys(candidates):
        if path.is_file():
            return path
    raise FileNotFoundError(f"File {relative.name} tidak ditemukan. Letakkan di {relative.as_posix()} relatif terhadap root repository.")

def data_file(name):
    return resolve_file(Path('data') / name)

def geo_file(name):
    return resolve_file(Path('data/geo') / name)

def province_path():
    try:
        return geo_file('indonesia_adm1.geojson')
    except FileNotFoundError:
        return GEO / 'indonesia_adm1.geojson'

def validate_repository():
    required = [Path('data') / name for name in (
        'klassen_sold_num.csv', 'top25_domestik.csv', 'top25_internasional.csv',
        'trends_id.csv', 'trends_world.csv')]
    missing = []
    for name in required:
        try:
            resolve_file(name)
        except FileNotFoundError:
            missing.append(name.as_posix())
    # A complete shapefile bundle must live in the same directory.
    try:
        shp = geo_file('naturalearth/naturalearth_lowres.shp')
        for ext in ('.shx', '.dbf', '.prj'):
            if not shp.with_suffix(ext).is_file():
                missing.append('naturalearth_lowres' + ext + ' (satu folder dengan .shp)')
    except FileNotFoundError:
        missing.append('data/geo/naturalearth/naturalearth_lowres.shp')
    return missing

# Google Trends English -> province name, approximate reference point (lon, lat).
PROVINCES = {
'East Java':('Jawa Timur',112.75,-7.25),'Central Java':('Jawa Tengah',110.42,-6.97),'Special Region of Yogyakarta':('DI Yogyakarta',110.37,-7.80),'Central Kalimantan':('Kalimantan Tengah',113.92,-2.21),'North Kalimantan':('Kalimantan Utara',117.37,2.85),'Banten':('Banten',106.15,-6.12),'Special Capital Region of Jakarta':('DKI Jakarta',106.85,-6.21),'East Kalimantan':('Kalimantan Timur',117.15,-0.50),'Bali':('Bali',115.22,-8.65),'West Java':('Jawa Barat',107.61,-6.92),'South Kalimantan':('Kalimantan Selatan',114.59,-3.32),'North Maluku':('Maluku Utara',127.57,0.73),'Papua':('Papua',140.71,-2.53),'West Papua':('Papua Barat',134.08,-0.86),'West Sulawesi':('Sulawesi Barat',118.89,-2.68),'Aceh':('Aceh',95.32,5.55),'Bangka Belitung Islands':('Kepulauan Bangka Belitung',106.11,-2.13),'Bengkulu':('Bengkulu',102.27,-3.80),'Gorontalo':('Gorontalo',123.06,0.54),'Jambi':('Jambi',103.61,-1.60),'West Kalimantan':('Kalimantan Barat',109.34,-0.03),'Riau Islands':('Kepulauan Riau',104.45,0.92),'Lampung':('Lampung',105.27,-5.43),'Maluku':('Maluku',128.18,-3.70),'West Nusa Tenggara':('Nusa Tenggara Barat',116.10,-8.58),'East Nusa Tenggara':('Nusa Tenggara Timur',123.61,-10.17),'Riau':('Riau',101.45,0.51),'North Sulawesi':('Sulawesi Utara',124.84,1.49),'West Sumatra':('Sumatera Barat',100.36,-0.95),'South East Sulawesi':('Sulawesi Tenggara',122.52,-3.99),'South Sulawesi':('Sulawesi Selatan',119.42,-5.14),'South Sumatra':('Sumatera Selatan',104.75,-2.99),'Central Sulawesi':('Sulawesi Tengah',119.87,-0.90),'North Sumatra':('Sumatera Utara',98.67,3.59)}
COUNTRIES={'Indonesia':('IDN',113.0,-2.5),'South Korea':('KOR',127.8,36.4),'Malaysia':('MYS',101.69,3.14),'Singapore':('SGP',103.82,1.35),'United States':('USA',-98.5,39.5),'Brazil':('BRA',-51.9,-14.2),'Canada':('CAN',-106.3,56.1),'France':('FRA',2.21,46.6),'United Kingdom':('GBR',-3.44,55.38),'India':('IND',78.96,20.59),'Japan':('JPN',138.25,36.2),'Mexico':('MEX',-102.5,23.6)}

def norm(s):
    s=unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower()
    s=re.sub(r'\b(provinsi|propinsi|province|prov)\b',' ',s).replace('sumatra','sumatera')
    return re.sub(r'[^a-z0-9]+',' ',s).strip()

ALIASES={norm(v[0]):v[0] for v in PROVINCES.values()}
ALIASES.update({norm(k):v[0] for k,v in PROVINCES.items()})
for name,alias in {'Nanggroe Aceh Darussalam':'Aceh','Jakarta':'DKI Jakarta','Daerah Khusus Ibukota Jakarta':'DKI Jakarta','DKI':'DKI Jakarta','Yogyakarta':'DI Yogyakarta','Daerah Istimewa Yogyakarta':'DI Yogyakarta','Jogjakarta':'DI Yogyakarta','Bangka Belitung':'Kepulauan Bangka Belitung','Kep Riau':'Kepulauan Riau','Kep Bangka Belitung':'Kepulauan Bangka Belitung','Irian Jaya':'Papua','Irian Jaya Barat':'Papua Barat','Jakarta Raya':'DKI Jakarta','D I Yogyakarta':'DI Yogyakarta','D K I Jakarta':'DKI Jakarta','Daerah Khusus Jakarta':'DKI Jakarta','Special Region of Jakarta':'DKI Jakarta','South East Sulawesi':'Sulawesi Tenggara','Southeast Sulawesi':'Sulawesi Tenggara'}.items(): ALIASES[norm(name)]=alias

def trend(mode):
    df=pd.read_csv(data_file('trends_id.csv' if mode=='Nasional' else 'trends_world.csv'))
    df=df.rename(columns={'Region':'region','bojonegoro':'score'})
    df['score']=pd.to_numeric(df.score,errors='coerce')
    ref=PROVINCES if mode=='Nasional' else COUNTRIES
    df[['key','lon','lat']]=pd.DataFrame([ref.get(x,(x,None,None)) for x in df.region],index=df.index)
    return df

def load_world():
    g=gpd.read_file(geo_file('naturalearth/naturalearth_lowres.shp')).to_crs(4326)
    g['key']=g.iso_a3;g.loc[g.name.eq('France'),'key']='FRA';g['label']=g.name
    return g[['key','label','geometry']]

def fetch_id():
    """Try the HTML reference source first; fallback to geoBoundaries ADM1 API."""
    path=province_path()
    GEO.mkdir(parents=True, exist_ok=True)
    if path.exists(): return path
    errors=[]
    for url in ['https://raw.githubusercontent.com/superpikar/indonesia-geojson/master/indonesia-province-simple.json','https://cdn.jsdelivr.net/gh/superpikar/indonesia-geojson@master/indonesia-province-simple.json','https://www.geoboundaries.org/api/current/gbOpen/IDN/ADM1/']:
        try:
            r=requests.get(url,timeout=(5,20));r.raise_for_status();j=r.json();source=url
            if 'simplifiedGeometryGeoJSON' in j or 'gjDownloadURL' in j:
                source=j.get('simplifiedGeometryGeoJSON') or j['gjDownloadURL'];r=requests.get(source,timeout=(5,25));r.raise_for_status();j=r.json()
            if j.get('type')!='FeatureCollection' or len(j.get('features',[]))<20: raise ValueError('Bukan batas ADM1 lengkap')
            tmp=path.with_suffix('.tmp.geojson');tmp.write_text(json.dumps(j),encoding='utf-8')
            g=read_id(tmp)
            if len(set(g.key)&set(PROVINCES[k][0] for k in PROVINCES))<25: raise ValueError('Nama wilayah tidak cukup cocok')
            tmp.replace(path)
            (GEO/'indonesia_source.txt').write_text(source+'\n'+url,encoding='utf-8');return path
        except Exception as e: errors.append(str(e))
    raise RuntimeError('Batas provinsi belum tersedia: '+' | '.join(errors))

def read_id(path):
    g=gpd.read_file(path).to_crs(4326)
    # Select column by maximum count of normalized matches, not fixed header.
    candidates=[c for c in g.columns if c!='geometry']
    if not candidates: raise ValueError('Tidak ada atribut nama')
    col=max(candidates,key=lambda c:g[c].map(lambda x:norm(x) in ALIASES).sum())
    g['label']=g[col].astype(str);g['key']=g.label.map(lambda x:ALIASES.get(norm(x),x))
    return g[['key','label','geometry']]

def joined(mode, download=False):
    t=trend(mode)
    if mode=='Nasional':
        p=province_path()
        if download and not p.exists(): fetch_id()
        if p.exists(): g=read_id(p);geometry_mode='ADM1 provinsi'
        else: g=load_world().query("key == 'IDN'").copy();g['key']='__outline__';geometry_mode='Garis batas negara + titik referensi'
    else: g=load_world();geometry_mode='Natural Earth negara (resolusi rendah)'
    g=g.merge(t[['key','region','score']],on='key',how='left',validate='many_to_one')
    matched=set(g.key);t['join_status']=t.key.map(lambda k:'polygon' if k in matched else 'titik referensi')
    return g,t,geometry_mode

def prepare(download=False):
    GEO.mkdir(parents=True, exist_ok=True)
    for mode,tag in [('Nasional','id'),('Internasional','world')]:
        try: g,t,kind=joined(mode,download)
        except Exception as e:
            print(e);g,t,kind=joined(mode,False)
        g.to_file(GEO/f'{tag}_joined.geojson',driver='GeoJSON')
        t.to_csv(GEO/f'{tag}_join_audit.csv',index=False)
        print(mode,kind,t.join_status.value_counts().to_dict())

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--download',action='store_true');prepare(p.parse_args().download)
