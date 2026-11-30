# Pronóstico del precio de bolsa de energía en Colombia

Proyecto del curso de Minería de Datos (Universidad Pontificia Bolivariana, 2026) con la metodología CRISP-DM.
La aplicación estima el **precio de bolsa promedio del día siguiente (COP/kWh)** con la información disponible al cierre del día anterior.

**Equipo:** Gustavo Mendoza · Jorge Rodríguez · Lensy Castaño · Santiago Vélez

## Aplicación

- **App en Streamlit:** _(enlace pendiente)_
- **Pronóstico del precio:** simular un escenario a partir de un día de la historia o cargar un archivo propio (CSV o Excel) y descargar los pronósticos en Excel.
- **Nivel de precio (Bajo/Medio/Alto):** módulo de clasificación, pendiente de integrar.

## Modelo de regresión

Ensamble por promedio de Ridge, SVR y XGBoost que pronostica la variación diaria del log(precio). En la prueba walk-forward (enero 2025 – octubre 2026) obtuvo un MAE de 32,97 COP/kWh, 12,7 % menor que repetir el precio del día anterior.

## Estructura

```
streamlit_app.py      aplicación
src/features.py       construcción de variables (misma lógica del notebook de regresión)
models/               modelo entrenado (.pkl), metadatos y pronósticos de la prueba
data/                 base original y base limpia (datos públicos de XM, BanRep, NOAA y ERA5)
notebooks/            preparación de datos, regresión y selección de factores
```

## Ejecución local

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Use Python 3.13. Las versiones de `requirements.txt` son las del entrenamiento del modelo; cambiarlas puede impedir cargar el `.pkl`.
Para ejecutar los notebooks en Google Colab, suba el CSV de `data/` correspondiente al panel de archivos.
