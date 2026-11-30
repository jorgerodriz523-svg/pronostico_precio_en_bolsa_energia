# Pronóstico del precio de bolsa de energía en Colombia

Proyecto del curso de Minería de Datos con la metodología CRISP-DM.
La aplicación estima el **precio de bolsa promedio del día siguiente (COP/kWh)** con la información disponible al cierre del día anterior.

**Equipo:** Gustavo Mendoza · Jorge Rodríguez · Lensy Castaño · Santiago Vélez

## Aplicación

- **Repositorio:** https://github.com/jorgerodriz523-svg/pronostico_precio_en_bolsa_energia
- **App en Streamlit:** https://pronosticoprecioenbolsaenergia.streamlit.app/ 
- **Pronóstico del precio:** simular un escenario a partir de un día de la historia o cargar un archivo propio (CSV o Excel) y descargar los pronósticos en Excel.
- **Nivel de precio (Bajo/Medio/Alto):** el nivel esperado aparece junto a cada pronóstico; la pestaña muestra el desempeño del clasificador.

## Modelo de regresión

Ensamble por promedio de Ridge, SVR y XGBoost que pronostica la variación diaria del log(precio). En la prueba walk-forward (enero 2025 – octubre 2026) obtuvo un MAE de 32,97 COP/kWh, 12,7 % menor que repetir el precio del día anterior.

## Modelo de clasificación

Convierte en nivel Bajo/Medio/Alto el pronóstico del ensamble de regresión con los terciles del precio 2015–2023. En la prueba walk-forward obtuvo un F1 macro de 0,827 (repetir la categoría de ayer: 0,803) y un recall de la clase Alto de 0,926.

## Estructura

```
streamlit_app.py      aplicación
src/features.py       construcción de variables (misma lógica del notebook de regresión)
models/               modelos entrenados (.pkl), metadatos y pronósticos de la prueba
data/                 base original y base limpia (datos públicos de XM, BanRep, NOAA y ERA5)
notebooks/            00 preparación · 01 regresión · 02 clasificación · 03 clustering · 04 selección de factores
docs/                 informe en PDF y capturas de la app
```

## Ejecución local

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Use Python 3.13. Las versiones de `requirements.txt` son las del entrenamiento del modelo; cambiarlas puede impedir cargar el `.pkl`.
Para ejecutar los notebooks en Google Colab, suba al panel de archivos el CSV que cada uno lee: `precio_bolsa_colombia_diario_2015_2026.csv` (00), `precio_bolsa_colombia_diario_2015_2026_Actual.csv` (03, es la misma base original) o `precio_bolsa_limpio.csv` (01, 02 y 04).
