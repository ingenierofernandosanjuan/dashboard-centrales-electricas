# ⚡ Panorama Global de Generación Eléctrica

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://centrales-electricas-sanjuan.streamlit.app)

Dashboard interactivo construido con Streamlit que presenta los resultados del análisis exploratorio (EDA) del **Global Power Plant Database** del World Resources Institute, con 28 664 centrales eléctricas de todo el mundo.

El tablero está pensado para personas sin formación en estadística. Permite filtrar las centrales por tecnología y por capacidad instalada, y ver cómo cambian las métricas, las gráficas y la comparación entre parques solares y eólicos.

Este trabajo hace parte de la Tarea 4 del curso Programación para el análisis de datos, y presenta las conclusiones obtenidas en el EDA de la Tarea 3.

## Vista del dashboard

![Captura del dashboard](captura_dashboard.jpg)

**Dashboard publicado:** https://centrales-electricas-sanjuan.streamlit.app

## Hallazgos principales

1. **Hay muchas centrales renovables, pero son pequeñas.** Las hidráulicas, solares y eólicas son cerca del 61 % de las centrales, mientras que el carbón y la energía nuclear tienen menos plantas pero mucho más grandes.
2. **Los parques eólicos son más grandes que los solares.** En promedio miden 45.8 MW frente a 10.6 MW, y la prueba t de Welch confirma que la diferencia es real.
3. **El tamaño no lo es todo.** Las centrales grandes suelen producir más energía, pero la tecnología pesa mucho: una nuclear entrega cerca del 90 % de su energía posible en el año y una solar cerca del 20 %.
4. **Los datos tienen vacíos.** Solo 3 de cada 10 centrales reportan su generación de 2016, y la base tiene errores como coordenadas imposibles o generación negativa.

## Cómo ejecutarlo localmente

```bash
git clone https://github.com/ingenierofernandosanjuan/dashboard-centrales-electricas.git
cd dashboard-centrales-electricas
pip install -r requirements.txt
streamlit run app.py
```

## Archivos

- `app.py`: código del dashboard.
- `dataset.csv`: Global Power Plant Database, versión 1.1.0 (WRI, 2018).
- `requirements.txt`: librerías necesarias.

## Autor

**Fernando Antonio Sanjuan Navarro**
Programación para el análisis de datos (203008069)
Universidad Nacional Abierta y a Distancia (UNAD)
Diciembre de 2026
