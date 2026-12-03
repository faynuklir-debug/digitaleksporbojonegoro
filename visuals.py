from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from geo_pipeline import joined, ROOT

BG='#FAF7F2'; INK='#2F3632'; SAGE='#8FA893'; COLORS={'I':'#6E8872','II':'#C59562','III':'#759AB6','IV':'#C88E92','NA':'#AAA9A3'}
PALE={'I':'#E8F0E9','II':'#F9EBDD','III':'#E5EEF4','IV':'#F5E6E5'}
ORIGIN=(111.8869,-7.1525)

def fmt(x, decimals=0):
    if pd.isna(x): return '—'
    return f'{x:,.{decimals}f}'.replace(',','@').replace('.',',').replace('@','.')

def top_regions(t,mode,n=3):
    v=t[t.score.gt(0)].copy()
    if mode=='Internasional': v=v[v.key.ne('IDN')]
    v=v.sort_values(['score','region'],ascending=[False,True])
    if len(v)<=n:return v
    return v[v.score.ge(v.iloc[n-1].score)]  # retain all ties at cutoff

def polygons(geom):
    if geom is None or geom.is_empty:return
    if geom.geom_type=='Polygon': yield geom
    elif hasattr(geom,'geoms'):
        for g in geom.geoms:yield from polygons(g)

def fill(score):
    if pd.isna(score):return '#E8E4DC'
    if score==0:return '#DCE5E0'
    # sqrt colour scaling, tooltip always original 0–100
    a=np.sqrt(score/100);lo=np.array([219,234,221]);hi=np.array([79,126,90]);return '#'+''.join(f'{int(x):02x}' for x in lo+(hi-lo)*a)

def market_map(mode,g,t,selected='Semua wilayah'):
    fig=go.Figure()
    for _,r in g.iterrows():
        if mode=='Internasional' and r.label=='Antarctica':continue
        xs=[];ys=[]
        for poly in polygons(r.geometry):
            x,y=poly.exterior.xy;xs.extend(list(x)+[None]);ys.extend(list(y)+[None])
        if not xs:continue
        label=r.region if pd.notna(r.region) else r.label
        val='tidak tersedia' if pd.isna(r.score) else fmt(r.score)
        fig.add_trace(go.Scatter(x=xs,y=ys,mode='lines',fill='toself',fillcolor=fill(r.score),line=dict(color='#FFFFFF',width=0.6),name=str(label),hoveron='fills',hovertemplate=f'{label}<br>Indeks Trends: {val}<extra></extra>',showlegend=False))
    points=t.dropna(subset=['lon','lat']).copy()
    fig.add_trace(go.Scatter(x=points.lon,y=points.lat,mode='markers',marker=dict(size=7+10*np.sqrt(points.score.fillna(0)/100),color=points.score,colorscale=[[0,'#D7E6DB'],[1,'#54845D']],cmin=0,cmax=100,line=dict(width=1,color='white'),showscale=True,colorbar=dict(title='Trends',thickness=9,len=.55,x=.99)),customdata=np.stack([points.region,points.score,points.join_status],axis=1),hovertemplate='%{customdata[0]}<br>Indeks: %{customdata[1]}<br>Join: %{customdata[2]}<extra></extra>',name='Indeks Trends',showlegend=False))
    top=top_regions(t,mode)
    if selected!='Semua wilayah':top=t[t.region.eq(selected)]
    for i,(_,r) in enumerate(top.dropna(subset=['lon','lat']).iterrows()):
        x0,y0=ORIGIN;x1,y1=r.lon,r.lat
        a=np.linspace(0,1,70);cx=(x0+x1)/2;cy=min(78,(y0+y1)/2+max(1,abs(x1-x0)*.13))
        x=(1-a)**2*x0+2*(1-a)*a*cx+a*a*x1;y=(1-a)**2*y0+2*(1-a)*a*cy+a*a*y1
        c=['#D99B9B','#6E8872','#9BB5C9','#C3B8D5'][i%4]
        fig.add_trace(go.Scatter(x=x,y=y,mode='lines',line=dict(color=c,width=2.4,dash='dash'),hoverinfo='skip',showlegend=False))
        fig.add_trace(go.Scatter(x=[x1],y=[y1],mode='markers',marker=dict(symbol='circle',size=12,color=c,line=dict(color='white',width=1.5)),text=[r.region],hovertemplate='%{text}<extra></extra>',showlegend=False))
    fig.add_trace(go.Scatter(x=[ORIGIN[0]],y=[ORIGIN[1]],mode='markers+text',text=['Bojonegoro'],textposition='bottom center',marker=dict(size=12,color='#42664A',line=dict(color='white',width=2)),showlegend=False,hovertemplate='Bojonegoro · titik asal ilustratif<extra></extra>'))
    xr,yr=([94,142],[-12,7]) if mode=='Nasional' else ([-180,180],[-60,85])
    fig.update_layout(height=420,margin=dict(l=0,r=0,t=6,b=0),paper_bgcolor='#F5F9F5',plot_bgcolor='#F5F9F5',font=dict(color=INK,size=12),xaxis=dict(range=xr,visible=False,fixedrange=False),yaxis=dict(range=yr,visible=False,scaleanchor='x',scaleratio=1),dragmode='pan',hoverlabel=dict(bgcolor='white',font_color=INK))
    return fig

def klassen_chart(d,log=False):
    x0=float(d.ambang_dom_pct.iloc[0]);y0=float(d.ambang_int_pct.iloc[0]);v=d.dropna(subset=['share_dom','share_int']).copy();v=v[v.kuadran.isin(['I','II','III','IV'])]
    if log:
        tx=lambda x:np.log10(1+x); ax=tx(x0);ay=tx(y0)
    else:tx=lambda x:x;ax=x0;ay=y0
    xmax=max(float(tx(v.share_dom.max())) if len(v) else 1,ax)*1.15;ymax=max(float(tx(v.share_int.max())) if len(v) else 1,ay)*1.15
    fig=go.Figure()
    for q,box in {'III':(0,ax,ay,ymax),'I':(ax,xmax,ay,ymax),'IV':(0,ax,0,ay),'II':(ax,xmax,0,ay)}.items():
        fig.add_shape(type='rect',x0=box[0],x1=box[1],y0=box[2],y1=box[3],fillcolor=PALE[q],line_width=0,layer='below')
    fig.add_vline(x=ax,line_dash='dot',line_color='#747B73');fig.add_hline(y=ay,line_dash='dot',line_color='#747B73')
    for q in ['I','II','III','IV']:
        p=v[v.kuadran.eq(q)];ratio=pd.to_numeric(p.price_ratio,errors='coerce');sizes=np.where(ratio.gt(0),np.clip(9+4*np.sqrt(ratio.fillna(0)),9,24),9)
        custom=np.stack([p.product_type,p.share_dom,p.share_int,p.sold_total_dom,p.sold_total_int,p.evidence_dom,p.evidence_int,p.price_ratio],axis=1) if len(p) else None
        fig.add_trace(go.Scatter(x=tx(p.share_dom),y=tx(p.share_int),mode='markers',name=q,marker=dict(size=sizes,color=COLORS[q],line=dict(color='white',width=1),opacity=.85),customdata=custom,hovertemplate='%{customdata[0]}<br>Domestik: %{customdata[1]:.3f}%<br>Internasional: %{customdata[2]:.3f}%<br>Sold domestik: %{customdata[3]:,.0f}<br>Sold internasional: %{customdata[4]:,.0f}<br>Dom: %{customdata[5]}<br>Int: %{customdata[6]}<extra>Kuadran '+q+'</extra>'))
    fig.update_layout(height=350,margin=dict(l=40,r=8,t=8,b=45),paper_bgcolor='white',plot_bgcolor='white',font=dict(color=INK,size=11),legend=dict(orientation='h',y=1.12,x=0),xaxis=dict(title='Pangsa domestik (%)'+(' · log(1+x)' if log else ''),range=[-.02*xmax,xmax],gridcolor='#eee'),yaxis=dict(title='Pangsa internasional (%)'+(' · log(1+x)' if log else ''),range=[-.02*ymax,ymax],gridcolor='#eee'))
    return fig
