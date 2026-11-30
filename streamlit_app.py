"""Aplicación de pronóstico del precio de bolsa de energía en Colombia.

Proyecto de Minería de Datos — Universidad Pontificia Bolivariana (2026).
Autor de la app: Jorge Rodríguez
"""
import io
import json
import pickle
from pathlib import Path

import pandas as pd
import streamlit as st

from src import ui
from src.features import COLUMNAS_REQUERIDAS, HISTORIA_MINIMA, OBJETIVO, clasificar, pronosticar, validar_historia

RAIZ = Path(__file__).parent
st.set_page_config(page_title='Pronóstico del precio de bolsa', page_icon='⚡', layout='wide', initial_sidebar_state='collapsed')
st.markdown(ui.CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------------------- carga
@st.cache_resource
def cargar_modelo():
    with open(RAIZ / 'models' / 'modelo_regresion_precio_bolsa.pkl', 'rb') as f:
        modelo = pickle.load(f)
    meta = json.loads((RAIZ / 'models' / 'metadatos_modelo.json').read_text(encoding='utf-8'))
    return modelo, meta


@st.cache_resource
def cargar_clasificador():
    with open(RAIZ / 'models' / 'modelo_clasificacion_precio_bolsa.pkl', 'rb') as f:
        art = pickle.load(f)
    meta_c = json.loads((RAIZ / 'models' / 'metadatos_clasificacion.json').read_text(encoding='utf-8'))
    return art, meta_c


NIVELES = ['Bajo', 'Medio', 'Alto']
TONO_NIVEL = {0: 'celeste', 1: 'violeta', 2: 'naranja'}


def tarjeta_nivel(precio_pron, etiqueta='Nivel esperado'):
    clase, probs = clasificar(clf, [precio_pron])
    c, pr = int(clase[0]), probs[0][int(clase[0])]
    txt_p = '> 99 %' if pr > 0.99 else f'{pr * 100:.0f} %'
    return ui.kpi(etiqueta, NIVELES[c], f'probabilidad {txt_p}',
                  'barras', TONO_NIVEL[c], ui.NARANJA_OSC if c == 2 else None)


@st.cache_data
def cargar_historia():
    df = pd.read_csv(RAIZ / 'data' / 'precio_bolsa_limpio.csv', parse_dates=['fecha'], index_col='fecha')
    return df.sort_index()


@st.cache_data
def cargar_prueba():
    return pd.read_csv(RAIZ / 'models' / 'predicciones_prueba.csv', parse_dates=['fecha'], index_col='fecha')


def leer_archivo(archivo):
    df = pd.read_excel(archivo) if archivo.name.lower().endswith(('.xlsx', '.xls')) else pd.read_csv(archivo)
    if 'fecha' not in df.columns:
        raise ValueError('El archivo debe tener una columna "fecha".')
    df['fecha'] = pd.to_datetime(df['fecha'])
    return df.set_index('fecha').sort_index()


def a_excel(df: pd.DataFrame) -> bytes:
    buf = io.BytesIO()
    df.to_excel(buf, sheet_name='pronosticos')
    return buf.getvalue()


def html(contenido):
    st.markdown(contenido, unsafe_allow_html=True)


modelo, meta = cargar_modelo()
clf, meta_clf = cargar_clasificador()
FEATURES = meta['variables']
hist = cargar_historia()

html(ui.hero())
tab_reg, tab_clf, tab_des = st.tabs(['Pronóstico del precio', 'Nivel de precio (Bajo/Medio/Alto)', 'Desempeño del modelo'])

# ============================================================================= REGRESIÓN
with tab_reg:
    modo = st.segmented_control('Modo de ingreso', ['Simular escenario', 'Cargar mi archivo'], default='Simular escenario',
                                label_visibility='collapsed') or 'Simular escenario'

    # ------------------------------------------------------------------ escenario
    if modo == 'Simular escenario':
        resultados = st.container()

        st.markdown('### Ajuste las condiciones del día base')
        fmin = (hist.index.min() + pd.Timedelta(days=HISTORIA_MINIMA)).date()
        fmax = hist.index.max().date()
        dia_base = pd.Timestamp(st.date_input('Día base (D-1): los campos se cargan con sus valores reales', value=fmax,
                                              min_value=fmin, max_value=fmax, format='DD/MM/YYYY'))
        fila = hist.loc[dia_base]
        grupos = {
            'hidro': ('Hidrología', 'gota', '#0B3D91', [
                ('volumen_util_embalses_pct', 'Volumen útil de embalses (%)'), ('aportes_pct_media_hist', 'Aportes (% de la media histórica)'),
                ('aportes_caudal_m3s', 'Aportes hídricos (m³/s)'), ('vertimientos_gwh', 'Vertimientos (GWh)')]),
            'gen': ('Generación y demanda', 'llama', '#9A3412', [
                ('gen_termica_gwh', 'Generación térmica (GWh)'), ('demanda_gwh', 'Demanda (GWh)'),
                ('gen_hidraulica_gwh', 'Generación hidráulica (GWh)'), ('gen_solar_gwh', 'Generación solar (GWh)'),
                ('gen_eolica_gwh', 'Generación eólica (GWh)'), ('disponibilidad_real_gw', 'Disponibilidad real (GW)'),
                ('capacidad_efectiva_gw', 'Capacidad efectiva (GW)'), ('importaciones_gwh', 'Importaciones (GWh)'),
                ('exportaciones_gwh', 'Exportaciones (GWh)')]),
            'mercado': ('Mercado', 'pulso', '#4C1D95', [
                ('precio_bolsa_cop_kwh', 'Precio de bolsa del día base (COP/kWh)'), ('precio_escasez_cop_kwh', 'Precio de escasez vigente (COP/kWh)'),
                ('trm_cop_usd', 'TRM vigente (COP/USD)')]),
        }
        with st.form('escenario', border=False):
            valores = {}
            cols = st.columns(3, gap='medium')
            for col, (clave, (titulo, ic, color, campos)) in zip(cols, grupos.items()):
                with col, st.container(key=clave):
                    html(ui.titulo_grupo(titulo, ic, color))
                    for var, etiqueta in campos:
                        valores[var] = st.number_input(etiqueta, value=float(round(fila[var], 3)), min_value=0.0, format='%.3f',
                                                       key=f'{var}_{dia_base:%Y%m%d}')
            st.caption('La anomalía Niño 3.4 y la anomalía de lluvia se toman del histórico, porque se publican con varios días de rezago. '
                       'El pronóstico depende sobre todo del precio reciente: cambiar una sola variable del sistema tiene un efecto moderado.')
            st.form_submit_button('Pronosticar el precio de mañana')

        # El pronóstico se calcula siempre con los valores del formulario (los reales del día base al abrir la app)
        h = hist.loc[:dia_base].tail(120).copy()
        for var, v in valores.items():
            h.loc[dia_base, var] = v
        with resultados:
            todos = [c for g in grupos.values() for c in g[3]]
            fuera = [et for var, et in todos if not hist[var].min() <= valores[var] <= hist[var].max()]
            if fuera:
                st.warning('Estos valores están fuera del rango histórico (2015–2026) y el pronóstico puede ser poco confiable: ' + '; '.join(fuera))
            problemas = validar_historia(h)
            if problemas:
                st.error(' '.join(problemas))
            else:
                res = pronosticar(modelo, h, FEATURES)
                dia_d, p = res.index[-1], res['precio_pronosticado_cop_kwh'].iloc[-1]
                ant = valores['precio_bolsa_cop_kwh']
                gen_total = sum(valores[c] for c in ['gen_hidraulica_gwh', 'gen_termica_gwh', 'gen_solar_gwh', 'gen_eolica_gwh'])
                part = valores['gen_termica_gwh'] / gen_total * 100 if gen_total else 0
                tarjetas = [
                    ui.kpi(f'Pronóstico {dia_d:%d/%m/%Y}', ui.num(p), f'COP/kWh · {"▲" if p >= ant else "▼"} {ui.num(abs(p / ant - 1) * 100, 1)} % vs. día base',
                           'rayo', 'naranja', ui.NARANJA_OSC),
                    tarjeta_nivel(p),
                    ui.kpi('Precio día base', ui.num(ant), f'COP/kWh · {dia_base:%d/%m/%Y}', 'pulso', 'azul'),
                    ui.kpi('Embalses', f'{ui.num(valores["volumen_util_embalses_pct"], 1)} %', 'volumen útil', 'gota', 'celeste'),
                    ui.kpi('Generación térmica', f'{ui.num(valores["gen_termica_gwh"], 1)} GWh', f'{ui.num(part, 0)} % de la generación', 'llama', 'naranja'),
                ]
                if dia_d in hist.index:
                    real = hist.loc[dia_d, OBJETIVO]
                    tarjetas.append(ui.kpi('Precio real de ese día', ui.num(real), f'COP/kWh · error {p - real:+,.1f}'.replace(',', '.'), 'diana', 'violeta'))
                html(ui.fila_kpis(tarjetas))
                c1, c2 = st.columns([2, 1], gap='medium')
                with c1, st.container(key='tarjeta_grafica'):
                    st.plotly_chart(ui.grafica(h[OBJETIVO].tail(60), pd.Series([p], index=[dia_d]), 'Últimos 60 días y pronóstico'),
                                    width='stretch', config={'displayModeBar': False})
                with c2:
                    html(ui.medidor(ant, valores['precio_escasez_cop_kwh']))

    # ------------------------------------------------------------------ archivo
    else:
        st.markdown('### Cargue sus datos')
        st.markdown(f'Use un archivo CSV o Excel con **al menos {HISTORIA_MINIMA} días consecutivos** y las mismas columnas de la base del proyecto. '
                    'La app pronostica cada día con historia suficiente y el **día siguiente al último del archivo**.')
        plantilla = hist[COLUMNAS_REQUERIDAS].tail(60).reset_index()
        plantilla['fecha'] = plantilla['fecha'].dt.strftime('%Y-%m-%d')
        c1, c2 = st.columns([1, 2])
        c1.download_button('Descargar plantilla de ejemplo', plantilla.to_csv(index=False).encode('utf-8'), 'plantilla_precio_bolsa.csv', 'text/csv')
        with c2.expander('Columnas requeridas'):
            st.write(', '.join(['fecha'] + COLUMNAS_REQUERIDAS))
        archivo = st.file_uploader('Archivo de datos', type=['csv', 'xlsx'])
        if archivo is not None:
            try:
                datos = leer_archivo(archivo)
                problemas = validar_historia(datos)
            except Exception as e:
                datos, problemas = None, [f'No se pudo leer el archivo: {e}']
            if problemas:
                for pr in problemas:
                    st.error(pr)
            else:
                res = pronosticar(modelo, datos, FEATURES)
                sig = res.iloc[-1]
                cambio = sig['precio_pronosticado_cop_kwh'] / sig['precio_dia_anterior_cop_kwh'] - 1
                tarjetas = [ui.kpi(f'Pronóstico {res.index[-1]:%d/%m/%Y}', ui.num(sig['precio_pronosticado_cop_kwh']),
                                   f'COP/kWh · {"▲" if cambio >= 0 else "▼"} {ui.num(abs(cambio) * 100, 1)} % vs. último día', 'rayo', 'naranja', ui.NARANJA_OSC),
                            tarjeta_nivel(sig['precio_pronosticado_cop_kwh'], 'Nivel esperado del día siguiente')]
                res['nivel_pronosticado'] = [NIVELES[i] for i in clasificar(clf, res['precio_pronosticado_cop_kwh'])[0]]
                res['nivel_real'] = [NIVELES[i] if pd.notna(v) else None for i, v in
                                     zip(clasificar(clf, res['precio_real_cop_kwh'].fillna(1))[0], res['precio_real_cop_kwh'])]
                ev = res.dropna(subset=['precio_real_cop_kwh'])
                if len(ev):
                    mae = (ev['precio_real_cop_kwh'] - ev['precio_pronosticado_cop_kwh']).abs().mean()
                    mae_b = (ev['precio_real_cop_kwh'] - ev['precio_dia_anterior_cop_kwh']).abs().mean()
                    tarjetas += [ui.kpi('Error medio del modelo (MAE)', ui.num(mae), f'COP/kWh · {len(ev)} días con precio real', 'diana', 'azul'),
                                 ui.kpi('MAE de repetir el precio de ayer', ui.num(mae_b), f'COP/kWh · mejora del modelo {ui.num((1 - mae / mae_b) * 100, 1)} %', 'pulso', 'violeta')]
                html(ui.fila_kpis(tarjetas))
                if len(ev) and ev.index.min() <= pd.Timestamp(meta['entrenado_hasta']):
                    st.caption(f"Parte de estos días está dentro del periodo de entrenamiento (hasta el {pd.Timestamp(meta['entrenado_hasta']):%d/%m/%Y}), "
                               'así que el error mostrado es optimista. El desempeño fuera de muestra está en la pestaña "Desempeño del modelo".')
                with st.container(key='tarjeta_archivo'):
                    st.plotly_chart(ui.grafica(datos[OBJETIVO], res['precio_pronosticado_cop_kwh'], 'Precio real y pronosticado'),
                                    width='stretch', config={'displayModeBar': False})
                tabla = res.round(2).rename(columns={'precio_pronosticado_cop_kwh': 'Pronóstico (COP/kWh)', 'precio_real_cop_kwh': 'Real (COP/kWh)',
                                                      'precio_dia_anterior_cop_kwh': 'Día anterior (COP/kWh)',
                                                      'nivel_pronosticado': 'Nivel pronosticado', 'nivel_real': 'Nivel real'})
                tabla.index = tabla.index.strftime('%d/%m/%Y')
                st.dataframe(tabla, width='stretch')
                st.download_button('Descargar pronósticos en Excel', a_excel(res.round(4).set_axis(res.index.date)), 'pronosticos_precio_bolsa.xlsx',
                                   'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', type='primary')

# ============================================================================= CLASIFICACIÓN
with tab_clf:
    u1, u2 = clf['umbrales_cop_kwh']
    st.markdown('### Nivel esperado del precio del día siguiente')
    st.markdown(f'El nivel se calcula con los terciles del precio en el entrenamiento (2015–2023): **Bajo** hasta {ui.num(u1, 1)} COP/kWh, '
                f'**Medio** hasta {ui.num(u2, 1)} y **Alto** por encima. Aparece junto a cada pronóstico en la pestaña "Pronóstico del precio".')
    mc, bc = meta_clf['metricas_prueba_walk_forward'], meta_clf['linea_base_prueba']
    html(ui.fila_kpis([
        ui.kpi('F1 macro', ui.num(mc['F1 macro'], 3), f"repetir la categoría de ayer: {ui.num(bc['F1 macro'], 3)} · meta ≥ 0,70", 'diana', 'azul'),
        ui.kpi('Recall de la clase Alto', ui.num(mc['Recall Alto'], 3), f"referencia: {ui.num(bc['Recall Alto'], 3)} · meta ≥ 0,75", 'barras', 'naranja', ui.NARANJA_OSC),
        ui.kpi('Exactitud', f"{ui.num(mc['Exactitud'] * 100, 1)} %", f"referencia: {ui.num(bc['Exactitud'] * 100, 1)} %", 'pulso', 'violeta'),
        ui.kpi('AUC ROC', ui.num(mc['AUC ROC'], 3), 'promedio uno contra el resto', 'rayo', 'celeste'),
    ]))
    import plotly.graph_objects as go
    cm = meta_clf['matriz_confusion_prueba']
    fig = go.Figure(go.Heatmap(z=cm, x=NIVELES, y=NIVELES, text=cm, texttemplate='%{text}', textfont=dict(size=16),
                               colorscale=[[0, '#F3F6FB'], [1, ui.AZUL]], showscale=False,
                               hovertemplate='Real %{y} · pronosticado %{x}: %{z} días<extra></extra>'))
    fig.update_layout(title=dict(text='Matriz de confusión en la prueba walk-forward (2025–2026)', font=dict(family='Outfit, sans-serif', size=20, color=ui.TINTA)),
                      xaxis_title='Nivel pronosticado', yaxis_title='Nivel real', yaxis_autorange='reversed', height=380,
                      paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF', font=dict(family='Inter, sans-serif', color=ui.GRIS), margin=dict(l=10, r=10, t=60, b=10))
    with st.container(key='tarjeta_matriz'):
        st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})
    st.caption('Modelo seleccionado entre ocho métodos por validación cruzada temporal: convierte en clase el pronóstico del ensamble de '
               'regresión. Ningún día Alto se clasificó como Bajo ni al revés.')

# ============================================================================= DESEMPEÑO
with tab_des:
    st.markdown('### Desempeño en la prueba walk-forward (enero 2025 – octubre 2026)')
    st.markdown('El modelo se reentrenó cada mes con todo el historial disponible y pronosticó día a día, como se usaría en la operación. '
                'La referencia es repetir el precio del día anterior.')
    m, b = meta['metricas_prueba_walk_forward'], meta['linea_base_prueba']
    html(ui.fila_kpis([
        ui.kpi('MAE', ui.num(m['MAE']), f"COP/kWh · {ui.num((1 - m['MAE'] / b['MAE']) * 100, 1)} % menor que la referencia", 'diana', 'azul'),
        ui.kpi('RMSE', ui.num(m['RMSE']), f"COP/kWh · {ui.num((1 - m['RMSE'] / b['RMSE']) * 100, 1)} % menor que la referencia", 'pulso', 'violeta'),
        ui.kpi('MAPE', f"{ui.num(m['MAPE %'])} %", f"referencia {ui.num(b['MAPE %'])} %", 'rayo', 'naranja', ui.NARANJA_OSC),
    ]))
    prueba = cargar_prueba()
    with st.container(key='tarjeta_grafica_prueba'):
        st.plotly_chart(ui.grafica(prueba['precio_real'], prueba['pred_Ensamble promedio (Voting)'], 'Precio real y pronosticado en la prueba', 400),
                        width='stretch', config={'displayModeBar': False})
    st.caption(f"Modelo: {meta['modelo']} (Ridge + SVR + XGBoost), entrenado con datos hasta el {pd.Timestamp(meta['entrenado_hasta']):%d/%m/%Y}. "
               'Variables más influyentes: generación térmica del día anterior, desviación del precio frente a su media de 30 días y cambios recientes del precio.')

html(ui.pie())
