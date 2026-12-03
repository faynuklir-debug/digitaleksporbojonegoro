from pathlib import Path
import html
import pandas as pd
import streamlit as st
from geo_pipeline import joined, prepare, ROOT, data_file, province_path, validate_repository
from visuals import fmt, top_regions, market_map, klassen_chart, COLORS

st.set_page_config(page_title='Beyond Invisible Trade | Bojonegoro',page_icon='◈',layout='wide',initial_sidebar_state='collapsed')
DATA=ROOT/'data'
st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
.stApp{background:#FAF7F2;color:#2F3632;font-family:Inter,sans-serif}.block-container{max-width:1680px;padding-top:2rem;padding-bottom:2rem} h1,h2,h3{color:#2F3632;letter-spacing:-.035em} [data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border:1px solid #EAE4DA!important;border-radius:20px!important;box-shadow:0 6px 24px rgba(80,74,62,.045)} [data-testid="stMetric"]{background:#F5F7F3;border-radius:14px;padding:12px} [data-testid="stMetricValue"]{font-size:1.45rem} .eyebrow{font-size:11px;letter-spacing:.14em;font-weight:700;color:#6E8872;text-transform:uppercase}.subtle{font-size:12px;color:#767E78}.hero{border-bottom:1px solid #EAE4DA;padding:4px 0 18px}.hero h1{font-size:clamp(28px,3vw,48px);margin:.28rem 0}.hero p{font-size:14px;line-height:1.55;max-width:1100px;color:#59645C;margin:0}.section-num{font-size:11px;color:#6E8872;font-weight:700;letter-spacing:.12em}.rankrow{padding:10px 0;border-bottom:1px solid #F0EBE4}.rankhead{display:flex;justify-content:space-between;align-items:start;gap:8px;font-size:13px;font-weight:600}.ranktrack{height:9px;background:#F1EDE6;border-radius:30px;overflow:hidden;margin:6px 0}.rankfill{height:9px;border-radius:30px;transition:width .4s}.pill{font-size:11px;font-weight:600;padding:5px 9px;border-radius:999px;background:#E8F0E9;color:#536E56;display:inline-block}.target{background:#FAF7F2;border:1px solid #EAE4DA;border-radius:12px;padding:9px 11px;margin:5px 0;font-size:13px;display:flex;justify-content:space-between;gap:8px}.foot{font-size:11px;color:#767E78} [data-testid="stCaptionContainer"]{color:#69746C} .stButton button,.stDownloadButton button{border-radius:999px} div[data-testid="stHorizontalBlock"]{gap:1rem}
</style>''',unsafe_allow_html=True)

def esc(x):return html.escape(str(x))
@st.cache_data
def load():
    k=pd.read_csv(data_file('klassen_sold_num.csv'));k['kuadran']=k.kuadran.fillna('NA')
    a=pd.read_csv(data_file('top25_domestik.csv'));b=pd.read_csv(data_file('top25_internasional.csv')).rename(columns={'product_type_id':'product_type'})
    return k,a,b
@st.cache_data(show_spinner=False)
def geo(mode):return joined(mode,False)

missing = validate_repository()
if missing:
    st.error('Berkas proyek belum lengkap. Periksa struktur folder GitHub berikut:')
    st.code('\n'.join(missing), language='text')
    st.stop()
k,a,b=load()
st.markdown('''<div class="hero"><div class="eyebrow">Policy Geo-Dashboard &nbsp; / &nbsp; Kabupaten Bojonegoro</div><h1>Beyond Invisible Trade</h1><p>Democratizing Global Market Access for Local MSMEs through E-Commerce, Big Data, and Artificial Intelligence as a Strategy for Economic Growth in Bojonegoro : A Policy Geo-Dashboard Approach</p></div>''',unsafe_allow_html=True)
st.caption('Eksplorasi minat pencarian, penjualan e-commerce, dan strategi pengembangan akses pasar UMKM · Google Trends 1 Jan–3 Des 2026 · data produk dari berkas penelitian.')
q1,q2,q3,q4=st.columns(4)
q1.metric('Kategori lintas pasar',len(k));q2.metric('Kuadran dapat dinilai',int(k.kuadran.ne('NA').sum()));q3.metric('Sold_num domestik',fmt(k.denominator_dom.iloc[0]));q4.metric('Sold_num internasional¹',fmt(k.denominator_int.iloc[0]))
st.caption('¹ Penjualan aktual + estimasi OLS, bukan transaksi terverifikasi. Cakupan domestik Bojonegoro, internasional terkait Jawa Timur. Angka KPI berasal dari CSV Klassen, bukan penjumlahan Top 25 lama.')
left,mid,right=st.columns([1.42,1,1.13],gap='medium')
with left:
    with st.container(border=True):
        st.markdown('<div class="section-num">01 / MARKET ATLAS</div>',unsafe_allow_html=True);st.subheader('Pemetaan potensi pasar')
        mode=st.radio('Cakupan peta',['Nasional','Internasional'],horizontal=True,key='map_mode',label_visibility='collapsed')
        if mode=='Nasional' and not province_path().exists():
            if st.button('Muat batas provinsi otomatis',key='download_geo',help='Membutuhkan internet. Jika gagal, peta titik tetap tersedia.'):
                from geo_pipeline import fetch_id
                try:
                    with st.spinner('Mengunduh batas ADM1 dan menggabungkan data…'):fetch_id();prepare(False)
                    geo.clear();st.rerun()
                except Exception as e:st.warning(f'Unduhan tidak berhasil. Peta titik tetap tersedia. {e}')
        g,t,kind=geo(mode)
        selected=st.selectbox('Sorot wilayah',['Semua wilayah']+t.region.tolist(),key='map_region_'+mode)
        st.plotly_chart(market_map(mode,g,t,selected),use_container_width=True,config={'displayModeBar':False,'scrollZoom':True},key='map_'+mode)
        st.caption(kind+' · warna indeks 0–100; abu-abu berarti tidak tersedia. Garis dari Bojonegoro adalah ilustrasi sasaran riset, bukan rute perdagangan.')
        if mode=='Nasional' and 'ADM1' not in kind:st.info('Batas provinsi belum tersedia. Peta saat ini menampilkan titik referensi provinsi, bukan choropleth ADM1.')
        top=top_regions(t,mode)
        st.markdown('**Wilayah minat tertinggi**')
        if len(top)>3:st.caption('Seluruh wilayah yang seri pada batas Top 3 ditampilkan.')
        if mode=='Internasional':st.caption('Indonesia dikeluarkan dari pemeringkatan luar negeri, tetapi tetap terlihat di peta.')
        for _,r in top.iterrows():st.markdown(f'<div class="target"><span>{esc(r.region)}</span><b>{fmt(r.score)}</b></div>',unsafe_allow_html=True)
        with st.expander('Data Trends & audit join'):
            st.dataframe(t[['region','score','join_status']],hide_index=True,use_container_width=True)
            st.download_button('Unduh audit geografis',t.to_csv(index=False),'audit_geo_'+mode+'.csv','text/csv')
        st.caption('Trends mengukur minat pencarian relatif atas kata “bojonegoro”; 0 bukan bukti tidak ada pencarian. Indeks nasional dan dunia dinormalisasi terpisah.')
with mid:
    with st.container(border=True):
        st.markdown('<div class="section-num">02 / PRODUCT INTELLIGENCE</div>',unsafe_allow_html=True);st.subheader('Produk teratas')
        pm=st.radio('Cakupan produk',['Nasional','Internasional'],horizontal=True,key='prod_mode',label_visibility='collapsed');suf='dom' if pm=='Nasional' else 'int'
        basis=st.selectbox('Basis kategori',['Kategori seragam (Klassen)','Top 25 BERTopic asli'],key='basis');q=st.text_input('Cari produk',placeholder='Ledre, kaos, batik…',key='product_search');n=st.selectbox('Jumlah produk',[7,15,25,66],index=0)
        if basis.startswith('Kategori'):
            p=k[['product_type','sold_total_'+suf,'share_'+suf,'kuadran']].rename(columns={'sold_total_'+suf:'total_sold_num','share_'+suf:'share'}).copy();p['price_range_label']='—'
        else:
            p=(a if pm=='Nasional' else b).copy();p['share']=float('nan');p['kuadran']='—'
            st.caption('Kategori Top 25 berasal dari model berbeda. Tidak di-join paksa ke kategori Klassen; harga mengikuti CSV asli.')
        p=p[p.product_type.str.contains(q,case=False,regex=False,na=False)].dropna(subset=['total_sold_num']).sort_values('total_sold_num',ascending=False).head(n)
        if p.empty:st.info('Tidak ada produk yang cocok.')
        else:
            maxval=max(1,p.total_sold_num.max());palette=['#8FA893','#F4C7A1','#D99B9B','#E3B69D','#9BB5C9','#C3B8D5','#A5C6D6']
            for i,(_,r) in enumerate(p.iterrows()):
                desc=('Pangsa '+fmt(r.share,2)+'% · Kuadran '+str(r.kuadran)) if pd.notna(r.share) else str(r.price_range_label)
                st.markdown(f'<div class="rankrow"><div class="rankhead"><span>{i+1:02d} · {esc(r.product_type)}</span><span>{fmt(r.total_sold_num)}</span></div><div class="ranktrack"><div class="rankfill" style="width:{max(0,min(100,100*r.total_sold_num/maxval)):.2f}%;background:{palette[i%7]}"></div></div><div class="subtle">{esc(desc)}</div></div>',unsafe_allow_html=True)
            st.caption('Panjang bar relatif terhadap produk tertinggi pada hasil filter. Angka adalah sold_num, bukan ulasan.')
            if basis.startswith('Kategori'):
                sel=st.selectbox('Detail produk',p.product_type.tolist(),key='product_detail');r=k[k.product_type.eq(sel)].iloc[0]
                st.markdown(f'**{esc(sel)} · Kuadran {esc(r.kuadran)}**')
                st.write(r.strategi);st.caption(r.alasan)
                st.dataframe(pd.DataFrame({'Pasar':['Domestik','Internasional'],'Aktual':[r.actual_sum_dom,r.actual_sum_int],'Estimasi':[r.estimated_sum_dom,r.estimated_sum_int],'Coverage':[r.coverage_dom,r.coverage_int]}),hide_index=True,use_container_width=True,column_config={'Coverage':st.column_config.NumberColumn(format='percent')})
            else:
                st.download_button('Unduh ranking',p.to_csv(index=False),'ranking_'+pm+'.csv','text/csv')
        st.caption('Top 25 domestik dan internasional lama memiliki cakupan dan kategori berbeda. Jangan membandingkan ID topik antarfile.')
with right:
    with st.container(border=True):
        st.markdown('<div class="section-num">03 / POLICY TYPOLOGY</div>',unsafe_allow_html=True);st.subheader('Tipologi Klassen')
        st.caption('Adaptasi berbasis pangsa sold_num, bukan pertumbuhan ekonomi.')
        row1=st.columns(2);row2=st.columns(2)
        for col,q,label in [(row1[0],'III','Potensial internasional'),(row1[1],'I','Unggulan relatif'),(row2[0],'IV','Prioritas rendah'),(row2[1],'II','Berkembang domestik')]:
            with col:st.markdown(f'<div style="border:1px solid #EAE4DA;border-radius:12px;padding:10px;margin:3px 0;background:#FAF7F2"><span style="color:{COLORS[q]};font-weight:700">{q} · {int(k.kuadran.eq(q).sum())}</span><br><span class="subtle">{label}</span></div>',unsafe_allow_html=True)
        log=st.toggle('Perbesar area pangsa kecil (log1p)',value=True);st.plotly_chart(klassen_chart(k,log),use_container_width=True,config={'displayModeBar':False},key='klassen_chart')
        st.caption(f'Ambang asli: D {fmt(k.ambang_dom_pct.iloc[0],4)}% · I {fmt(k.ambang_int_pct.iloc[0],4)}%. NA = {int(k.kuadran.eq("NA").sum())} kategori; tidak digambarkan. Bubble seragam jika rasio harga tidak tersedia.')
        qs=st.selectbox('Filter kuadran',['Semua','I','II','III','IV','NA'],key='q_filter');v=k if qs=='Semua' else k[k.kuadran.eq(qs)]
        cat=st.selectbox('Pilih kategori untuk strategi',v.product_type.tolist(),key='q_product');r=v[v.product_type.eq(cat)].iloc[0]
        st.markdown(f'<span class="pill">{esc(r.tipologi)}</span>',unsafe_allow_html=True)
        st.write(r.strategi);st.caption(r.alasan)
        c1,c2=st.columns(2);c1.metric('Pangsa D',fmt(r.share_dom,3)+'%' if pd.notna(r.share_dom) else 'NA');c2.metric('Pangsa I',fmt(r.share_int,3)+'%' if pd.notna(r.share_int) else 'NA')
        st.caption(f'Bukti D: {r.evidence_dom} · I: {r.evidence_int}. Tidak teramati ≠ tidak ada permintaan.')
        st.download_button('Unduh klasifikasi terfilter',v.to_csv(index=False),'klassen_terfilter.csv','text/csv',use_container_width=True)

with st.container(border=True):
    st.markdown('<div class="section-num">04 / EVIDENCE & POLICY</div>',unsafe_allow_html=True);st.subheader('Matriks bukti dan strategi')
    t1,t2,t3=st.tabs(['Seluruh kategori Klassen','Ringkasan BERTopic asli','Metodologi & batasan'])
    with t1:
        cols=['product_type','kuadran','tipologi','share_dom','share_int','sold_total_dom','sold_total_int','actual_sum_dom','estimated_sum_dom','actual_sum_int','estimated_sum_int','coverage_dom','coverage_int','price_ratio','strategi','alasan']
        st.dataframe(k[cols],hide_index=True,use_container_width=True,column_config={'share_dom':st.column_config.NumberColumn('Pangsa D (%)',format='%.3f'),'share_int':st.column_config.NumberColumn('Pangsa I (%)',format='%.3f'),'coverage_dom':st.column_config.NumberColumn(format='percent'),'coverage_int':st.column_config.NumberColumn(format='percent')})
        st.download_button('Unduh CSV Klassen asli',(data_file('klassen_sold_num.csv')).read_bytes(),'klassen_sold_num.csv','text/csv')
    with t2:
        st.markdown('**Domestik — Bojonegoro**');st.dataframe(a,hide_index=True,use_container_width=True)
        st.markdown('**Internasional — Jawa Timur**');st.dataframe(b,hide_index=True,use_container_width=True)
    with t3:
        st.write('Peta: Google Trends kata “bojonegoro”, indeks 0–100 per cakupan. Tidak tersedia tabulasi produk × wilayah; pemilihan produk tidak mengubah skor geografis. Garis hanyalah ilustrasi arah eksplorasi pasar.')
        st.write('Produk: ringkasan Top 25 dari dua model lama dan kategori seragam dari klassen_sold_num.csv disajikan terpisah. Tidak ada penyamaan kategori otomatis, harga antarfile tidak digabung, dan rasio harga yang kosong tidak diimputasi.')
        st.write('Klassen: klasifikasi yang sudah disediakan pada CSV berdasarkan pangsa sold_num aktual dan prediksi OLS; median positif sebagai ambang. Tidak mengukur pertumbuhan, kapasitas produksi, maupun permintaan ekspor terverifikasi. Estimasi Etsy berpotensi dominan; coverage parsial dan NA harus diperhatikan.')
        st.write('Geometri: Natural Earth negara (resolusi rendah, public domain); provinsi Indonesia dimuat dari sumber dalam HTML atau geoBoundaries jika berhasil. Titik referensi bukan centroid presisi. Batas yang tidak cocok tetap berstatus tidak tersedia.')
st.caption('Beyond Invisible Trade · Research-to-policy prototype · Data sumber tidak diubah; interpretasi dibatasi sesuai cakupan masing-masing berkas.')
