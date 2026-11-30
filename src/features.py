"""Construcción de variables para el modelo de regresión del precio de bolsa.

Es la misma lógica del notebook 02_regresion_Jorge_Rodriguez.ipynb. Para predecir el
día D solo se usa información disponible al cierre de D-1 (ver Tabla 4 del informe).
Autor: Jorge Rodríguez
"""
import numpy as np
import pandas as pd
import holidays

OBJETIVO = 'precio_bolsa_cop_kwh'

# Columnas que debe tener el archivo de entrada (mismo esquema de la base limpia)
COLUMNAS_REQUERIDAS = [
    'precio_bolsa_cop_kwh', 'demanda_gwh', 'aportes_caudal_m3s', 'aportes_pct_media_hist',
    'volumen_util_embalses_pct', 'vertimientos_gwh', 'gen_hidraulica_gwh', 'gen_termica_gwh',
    'gen_solar_gwh', 'gen_eolica_gwh', 'disponibilidad_real_gw', 'capacidad_efectiva_gw',
    'importaciones_gwh', 'exportaciones_gwh', 'precio_escasez_cop_kwh', 'trm_cop_usd',
    'nino34_anom', 'lluvia_anomalia_mm',
]
HISTORIA_MINIMA = 45   # días: la ventana más larga es de 30 días más el rezago de publicación del clima

OPERATIVAS = ['demanda_gwh', 'aportes_caudal_m3s', 'aportes_pct_media_hist', 'volumen_util_embalses_pct',
              'gen_hidraulica_gwh', 'gen_termica_gwh', 'gen_solar_gwh', 'gen_eolica_gwh',
              'disponibilidad_real_gw', 'capacidad_efectiva_gw', 'importaciones_gwh', 'exportaciones_gwh']


def construir_variables(data: pd.DataFrame):
    """Devuelve (X, y): variables predictoras del día D y variación diaria del log(precio)."""
    d = data.copy()
    X = pd.DataFrame(index=d.index)
    p = d[OBJETIVO]
    lp = np.log(p)

    # Precio (log), ventanas que terminan en D-1
    X['log_precio_lag1'] = lp.shift(1)
    for k in [2, 3, 7, 14]:
        X[f'dif_log_precio_{k}d'] = lp.shift(1) - lp.shift(k)
    X['desv_ma7'] = lp.shift(1) - lp.shift(1).rolling(7).mean()
    X['desv_ma30'] = lp.shift(1) - lp.shift(1).rolling(30).mean()
    X['volatilidad_7d'] = lp.diff().shift(1).rolling(7).std()
    X['cambio_mismo_dia_sem_pasada'] = lp.shift(7) - lp.shift(8)

    # Operativas e hidrológicas con rezago de 1 día
    for c in OPERATIVAS:
        X[f'{c}_lag1'] = d[c].shift(1)
    X['log_vertimientos_lag1'] = np.log1p(d['vertimientos_gwh']).shift(1)
    X['aportes_pct_ma30_lag1'] = d['aportes_pct_media_hist'].shift(1).rolling(30).mean()
    X['delta_embalse_7d_lag1'] = d['volumen_util_embalses_pct'].shift(1) - d['volumen_util_embalses_pct'].shift(8)
    X['delta_termica_1d_lag1'] = d['gen_termica_gwh'].shift(1) - d['gen_termica_gwh'].shift(2)
    X['margen_reserva_gw_lag1'] = (d['disponibilidad_real_gw'] - d['demanda_gwh'] / 24).shift(1)

    # Regulatorio y macro (conocidos el día D)
    X['precio_escasez_cop_kwh'] = d['precio_escasez_cop_kwh']
    X['trm_cop_usd'] = d['trm_cop_usd']
    X['precio_vs_escasez_lag1'] = p.shift(1) / d['precio_escasez_cop_kwh'].shift(1)

    # Clima con rezago de publicación
    X['nino34_anom_lag7'] = d['nino34_anom'].shift(7)
    X['lluvia_anomalia_lag5'] = d['lluvia_anomalia_mm'].shift(5)
    X['lluvia_anomalia_ma30_lag5'] = d['lluvia_anomalia_mm'].shift(5).rolling(30).mean()

    # Calendario
    festivos = holidays.Colombia(years=range(d.index.year.min(), d.index.year.max() + 1))
    dia, mes = d.index.dayofweek, d.index.month
    X['dia_sin'], X['dia_cos'] = np.sin(2 * np.pi * dia / 7), np.cos(2 * np.pi * dia / 7)
    X['mes_sin'], X['mes_cos'] = np.sin(2 * np.pi * mes / 12), np.cos(2 * np.pi * mes / 12)
    X['festivo'] = d.index.isin(pd.to_datetime(list(festivos.keys()))).astype(int)
    X['fin_semana'] = (dia >= 5).astype(int)

    y = (lp - lp.shift(1)).rename('var_log_precio')
    return X, y


def a_precio(X: pd.DataFrame, pred_var) -> np.ndarray:
    """Convierte la variación pronosticada en precio: precio_D = precio_(D-1) * exp(variación)."""
    return np.exp(X['log_precio_lag1'].values + np.asarray(pred_var))


def validar_historia(df: pd.DataFrame) -> list:
    """Devuelve una lista de problemas encontrados en el archivo de entrada (vacía si está bien)."""
    problemas = []
    faltan = [c for c in COLUMNAS_REQUERIDAS if c not in df.columns]
    if faltan:
        problemas.append('Faltan columnas: ' + ', '.join(faltan))
        return problemas
    if df.index.duplicated().any():
        problemas.append('Hay fechas duplicadas.')
    saltos = (df.index.to_series().diff().dt.days > 1).sum()
    if saltos:
        problemas.append(f'La serie tiene {saltos} salto(s) de fecha; debe ser diaria y continua.')
    if len(df) < HISTORIA_MINIMA:
        problemas.append(f'Se necesitan al menos {HISTORIA_MINIMA} días consecutivos; el archivo tiene {len(df)}.')
    nulos = df[COLUMNAS_REQUERIDAS].isna().sum()
    if nulos.any():
        problemas.append('Hay valores vacíos en: ' + ', '.join(nulos[nulos > 0].index))
    if (df[OBJETIVO] <= 0).any():
        problemas.append('El precio de bolsa debe ser mayor que 0.')
    return problemas


def pronosticar(modelo, historia: pd.DataFrame, features: list) -> pd.DataFrame:
    """Pronostica cada día de la historia que tenga ventanas completas y el día siguiente al último.

    Para el día siguiente se asumen vigentes el precio de escasez y la TRM del último día.
    """
    h = historia[COLUMNAS_REQUERIDAS].sort_index().copy()
    siguiente = h.index.max() + pd.Timedelta(days=1)
    ext = pd.concat([h, pd.DataFrame(index=[siguiente])])
    ext.loc[siguiente, ['precio_escasez_cop_kwh', 'trm_cop_usd']] = h.iloc[-1][['precio_escasez_cop_kwh', 'trm_cop_usd']].values
    ext.loc[siguiente, OBJETIVO] = h[OBJETIVO].iloc[-1]   # marcador: no se usa como predictor
    X, _ = construir_variables(ext)
    X = X[features].dropna()
    pred = a_precio(X, modelo.predict(X))
    out = pd.DataFrame({'precio_pronosticado_cop_kwh': pred}, index=X.index)
    out['precio_real_cop_kwh'] = h[OBJETIVO].reindex(out.index)
    out['precio_dia_anterior_cop_kwh'] = np.exp(X['log_precio_lag1'])
    out.index.name = 'fecha'
    return out


def clasificar(artefacto: dict, precio_pronosticado) -> tuple:
    """Nivel del precio (0 = Bajo, 1 = Medio, 2 = Alto) y probabilidades a partir del precio pronosticado.

    El modelo de clasificación seleccionado convierte el pronóstico del ensamble de regresión en clase con los
    umbrales del entrenamiento; las probabilidades suponen un error normal en log(precio) con desviación `sigma`.
    """
    from scipy.stats import norm
    u1, u2 = np.log(artefacto['umbrales_cop_kwh'])
    lp = np.log(np.asarray(precio_pronosticado, dtype=float))
    clase = np.select([lp <= u1, lp <= u2], [0, 1], 2)
    a, b = norm.cdf((u1 - lp) / artefacto['sigma']), norm.cdf((u2 - lp) / artefacto['sigma'])
    return clase, np.column_stack([a, b - a, 1 - b])
