"""Estilos y componentes visuales de la app (diseño "Hidro y térmica").

Autor: Jorge Rodríguez
"""
import pandas as pd
import plotly.graph_objects as go

AZUL, AZUL_OSC, NARANJA, NARANJA_OSC = '#1D5FC4', '#0B3D91', '#E8590C', '#C2410C'
TINTA, GRIS = '#0F1B2D', '#5B6B82'

ICONOS = {
    'rayo': '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    'pulso': '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
    'gota': '<path d="M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z"/>',
    'llama': '<path d="M12 3c1 4 5 5 5 10a5 5 0 0 1-10 0c0-3 2-4 2-6 2 1 3 3 3-4z"/>',
    'diana': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/>',
    'barras': '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    'alerta': '<path d="M12 9v4M12 17h.01M10.3 3.9 2 18a2 2 0 0 0 1.7 3h16.6a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>',
}
# color del trazo y fondo de la ficha de cada familia de ícono
TONOS = {'naranja': (NARANJA_OSC, '#FFE9DC'), 'azul': (AZUL, '#E3EEFF'), 'celeste': ('#0369A1', '#DDF3FF'),
         'violeta': ('#5B21B6', '#EDE7FF')}


def icono(nombre, color, tam=22):
    return (f'<svg width="{tam}" height="{tam}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONOS[nombre]}</svg>')


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');
html, body, .stApp { font-family: 'Inter', system-ui, sans-serif; }
.stMarkdown p, .stMarkdown li, label p, input, textarea, button p, [data-testid="stCaptionContainer"] { font-family: 'Inter', system-ui, sans-serif; }
.stApp { background: #F3F6FB; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1180px; padding-top: 1.2rem; padding-bottom: 3rem; }
h1, h2, h3 { font-family: 'Outfit', sans-serif !important; color: #0F1B2D; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid #DCE4F0; }
.stTabs [data-baseweb="tab"] { font-size: 15px; padding: 12px 18px; border-radius: 12px 12px 0 0; }
.stTabs [aria-selected="true"] { background: #FFFFFF; color: #0B3D91 !important; font-weight: 600; }
.stTabs [data-baseweb="tab-highlight"] { background-color: #0B3D91; }
[data-testid="stFormSubmitButton"] button, .stDownloadButton button[kind="primary"] {
  background: #E8590C; border: 0; color: #FFFFFF; font-weight: 700; border-radius: 12px; padding: 0.7rem 1.6rem; }
[data-testid="stFormSubmitButton"] button:hover, .stDownloadButton button[kind="primary"]:hover { background: #C2410C; color: #FFFFFF; }
[data-testid="stForm"] { background: #FFFFFF; border: 0; border-radius: 18px; padding: 24px 28px; box-shadow: 0 1px 2px rgba(15,27,45,.06); }
.st-key-hidro, .st-key-gen, .st-key-mercado { border-radius: 14px; padding: 16px; }
.st-key-hidro { background: #F0F6FF; } .st-key-gen { background: #FFF4EC; } .st-key-mercado { background: #F4F1FF; }
.st-key-tarjeta_grafica, .st-key-tarjeta_archivo, .st-key-tarjeta_grafica_prueba, .st-key-tarjeta_matriz { background: #FFFFFF; border-radius: 18px; padding: 20px 24px; box-shadow: 0 1px 2px rgba(15,27,45,.06); }
.hero { background: #0B3D91; color: #FFFFFF; border-radius: 22px; padding: 30px 36px; display: flex; flex-wrap: wrap;
  justify-content: space-between; align-items: center; gap: 20px; margin-bottom: 8px; }
.hero h1 { color: #FFFFFF !important; font-size: 42px; line-height: 1.08; margin: 10px 0; padding: 0; }
.hero p { color: #D6E4FF; font-size: 16px; line-height: 1.55; margin: 0; }
.hero .eyebrow { display: flex; align-items: center; gap: 8px; font-size: 13px; font-weight: 600; color: #BFD6FF; }
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(185px, 1fr)); gap: 16px; margin: 8px 0 18px; }
.kpi { background: #FFFFFF; border-radius: 16px; padding: 16px 14px; box-shadow: 0 1px 2px rgba(15,27,45,.06); display: flex; gap: 14px; align-items: flex-start; }
.kpi .ficha { width: 38px; height: 38px; flex: none; border-radius: 12px; display: flex; align-items: center; justify-content: center; }
.kpi .et { font-size: 13px; color: #5B6B82; }
.kpi .val { font-family: 'Outfit', sans-serif; font-size: 24px; white-space: nowrap; font-weight: 700; color: #0F1B2D; line-height: 1.2; }
.kpi .sub { font-size: 12px; color: #5B6B82; }
.medidor { background: #FFFFFF; border-radius: 18px; padding: 22px; box-shadow: 0 1px 2px rgba(15,27,45,.06); display: flex; flex-direction: column; gap: 12px; height: 100%; }
.medidor h3 { margin: 0; font-size: 20px; padding: 0; }
.medidor .grande { font-family: 'Outfit', sans-serif; font-size: 40px; font-weight: 700; color: #0B3D91; }
.barra { height: 14px; border-radius: 7px; background: #E7ECF3; } .barra > div { height: 14px; border-radius: 7px; background: #1D5FC4; }
.nota { background: #FFF4EC; color: #9A3412; border-radius: 12px; padding: 12px 14px; font-size: 13px; line-height: 1.5; display: flex; gap: 10px; }
.titulo-grupo { font-weight: 600; font-size: 14px; display: flex; align-items: center; gap: 6px; margin-bottom: 4px; }
.pie { border-top: 1px solid #DCE4F0; margin-top: 36px; padding-top: 14px; display: flex; flex-wrap: wrap; justify-content: space-between; gap: 10px; font-size: 13px; color: #5B6B82; }
.aviso { background: #FFFFFF; border-radius: 18px; padding: 28px; box-shadow: 0 1px 2px rgba(15,27,45,.06); display: flex; gap: 18px; align-items: flex-start; }
</style>
"""

ILUSTRACION = """<svg width="300" height="160" viewBox="0 0 320 170" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
<circle cx="270" cy="38" r="20" stroke="#FFC24B" stroke-width="2.5"/>
<path d="M270 6v8M270 62v8M238 38h8M294 38h8M248 16l5 5M287 55l5 5M292 16l-5 5M253 55l-5 5" stroke="#FFC24B" stroke-width="2.5"/>
<path d="M120 165 145 30h12l25 135M132 105h38M138 70h26M151 30l-30 22M151 30l30 22M121 52h60" stroke="#FFFFFF" stroke-width="2.5"/>
<path d="M181 52c30 14 60 16 95 4M121 52C90 66 55 70 20 62" stroke="#9CC2FF" stroke-width="2"/>
<path d="M0 150c20-10 35 10 55 0s35 10 55 0M200 150c20-10 35 10 55 0s35 10 55 0" stroke="#5EA8FF" stroke-width="2.5"/>
<path d="M20 120h40v30H20zM28 120v-18h8v18M44 120v-26h8v26" stroke="#FF8A4C" stroke-width="2.5"/></svg>"""


def hero():
    return (f'<div class="hero"><div style="max-width:620px">'
            f'<div class="eyebrow">{icono("rayo", "#FFC24B", 20)} Mercado de Energía Mayorista · Colombia</div>'
            '<h1>¿Cuánto costará la energía mañana?</h1>'
            '<p>Pronóstico del precio de bolsa (COP/kWh) a partir de la hidrología, la generación y el mercado del día anterior.</p>'
            f'</div>{ILUSTRACION}</div>')


def kpi(etiqueta, valor, sub, nombre_icono, tono, color_valor=None):
    trazo, fondo = TONOS[tono]
    estilo = f' style="color:{color_valor}"' if color_valor else ''
    return (f'<div class="kpi"><div class="ficha" style="background:{fondo}">{icono(nombre_icono, trazo)}</div>'
            f'<div><div class="et">{etiqueta}</div><div class="val"{estilo}>{valor}</div><div class="sub">{sub}</div></div></div>')


def fila_kpis(tarjetas):
    return '<div class="kpis">' + ''.join(tarjetas) + '</div>'


def medidor(precio, escasez):
    pct = precio / escasez * 100
    ancho = min(pct, 100)
    return (f'<div class="medidor"><h3>Distancia al techo regulatorio</h3>'
            '<div style="font-size:14px;color:#5B6B82;line-height:1.5">Precio del día base frente al precio de escasez vigente.</div>'
            f'<div class="grande">{pct:.0f} %</div><div class="barra"><div style="width:{ancho:.0f}%"></div></div>'
            f'<div style="display:flex;justify-content:space-between;font-size:12px;color:#5B6B82">'
            f'<span>{num(precio)} COP/kWh</span><span>Escasez: {num(escasez)}</span></div>'
            f'<div class="nota">{icono("alerta", NARANJA_OSC, 18)}<span>Cuanto más cerca del 100 %, más cerca está el mercado '
            'del techo regulatorio.</span></div></div>')


def titulo_grupo(texto, nombre_icono, color):
    return f'<div class="titulo-grupo" style="color:{color}">{icono(nombre_icono, color, 16)}{texto}</div>'


def pie():
    return ('<div class="pie"><span>Gustavo Mendoza · Jorge Rodríguez · Lensy Castaño · Santiago Vélez</span>'
            '<span>Minería de Datos · UPB 2026 · Datos: XM, Banco de la República, NOAA y ERA5</span></div>')


def num(x, dec=2):
    return f'{x:,.{dec}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def grafica(real: pd.Series, pron: pd.Series, titulo: str, alto=360):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=real.index, y=real.values, name='Precio real', mode='lines', fill='tozeroy', fillcolor='rgba(29,95,196,0.08)', line=dict(color=AZUL, width=2.2),
                             hovertemplate='%{y:,.1f} COP/kWh<extra>Real</extra>'))
    if len(pron) == 1 and len(real):
        # tramo punteado desde el último dato real hasta el pronóstico
        fig.add_trace(go.Scatter(x=[real.index[-1], pron.index[0]], y=[real.iloc[-1], pron.iloc[0]], mode='lines',
                                 line=dict(color=NARANJA, width=2, dash='dot'), showlegend=False, hoverinfo='skip'))
    fig.add_trace(go.Scatter(x=pron.index, y=pron.values, name='Pronóstico',
                             mode='markers' if len(pron) == 1 else 'lines',
                             line=dict(color=NARANJA, width=2.2), marker=dict(size=13, color=NARANJA, line=dict(color='#FFFFFF', width=2)),
                             hovertemplate='%{y:,.1f} COP/kWh<extra>Pronóstico</extra>'))
    if len(pron) == 1:
        fig.add_annotation(x=pron.index[0], y=pron.iloc[0], text=f'<b>{num(pron.iloc[0], 0)} COP/kWh</b>', showarrow=True,
                           arrowcolor=NARANJA, arrowwidth=1.5, ax=-60, ay=-45, font=dict(color=NARANJA_OSC, size=13),
                           bgcolor='#FFFFFF', bordercolor=NARANJA, borderpad=4)
    valores = pd.concat([real, pron])
    lo, hi = valores.min(), valores.max()
    fig.update_layout(title=dict(text=titulo, font=dict(family='Outfit, sans-serif', size=20, color=TINTA)),
                      template='plotly_white', hovermode='x unified', height=alto, paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF',
                      font=dict(family='Inter, sans-serif', color=GRIS), margin=dict(l=10, r=10, t=60, b=10),
                      legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1))
    fig.update_xaxes(showgrid=False, tickformat='%d/%m<br>%Y' if (valores.index.max() - valores.index.min()).days > 120 else '%d/%m')
    margen = (hi - lo) * 0.15 or hi * 0.1
    fig.update_yaxes(gridcolor='#E7ECF3', title='COP/kWh', range=[max(lo - margen, 0), hi + margen])
    return fig
