import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------
# Configuración general
# -----------------------------
st.set_page_config(page_title="Análisis de Datos de Vehículos", layout="wide")
st.header('Análisis de Datos de Vehículos')

# Paleta de colores variada
COLOR_SEQ = ['#2ecc71', '#3498db', '#f1c40f', '#e74c3c',
             '#e67e22', '#9b59b6', '#1abc9c', '#34495e']

# -----------------------------
# Lectura y preparación de datos
# -----------------------------


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    # Limpieza ligera
    if 'price' in df.columns:
        df = df[df['price'].notna()]
        df = df[df['price'] >= 0]
        upper_price = df['price'].quantile(0.99)
        df = df[df['price'] <= upper_price]
    if 'odometer' in df.columns:
        df = df[df['odometer'].notna()]
        df = df[df['odometer'] >= 0]
        upper_odo = df['odometer'].quantile(0.99)
        df = df[df['odometer'] <= upper_odo]
    if 'model_year' in df.columns:
        df['model_year'] = pd.to_numeric(df['model_year'], errors='coerce')
        df = df[df['model_year'].notna()]
    return df


car_data = load_data('vehicles_us.csv')

# -----------------------------
# Controles originales
# -----------------------------
build_histogram = st.checkbox('Construir histograma')
build_scatter = st.checkbox('Construir gráfico de dispersión')

# Histograma existente (odómetro)
if build_histogram and 'odometer' in car_data.columns:
    st.write('Histograma del odómetro')
    fig = px.histogram(
        car_data, x="odometer", nbins=50,
        title="Distribución del odómetro",
        labels={'odometer': 'Odómetro (km)'},
        color_discrete_sequence=[COLOR_SEQ[0]]
    )
    st.plotly_chart(fig, use_container_width=True)

# Scatter existente (Año vs Precio)
if build_scatter and {'model_year', 'price'}.issubset(car_data.columns):
    st.write('Gráfico de dispersión: Año vs Precio')
    fig_scatter = px.scatter(
        car_data, x="model_year", y="price",
        labels={'model_year': 'Año del modelo', 'price': 'Precio (USD)'},
        title="Relación entre Año del Modelo y Precio",
        opacity=0.5,
        color_discrete_sequence=[COLOR_SEQ[1]]
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# -----------------------------
# Nuevas visualizaciones
# -----------------------------
st.subheader("📊 Análisis de Precios")

# 1) Histograma de precios
if st.checkbox("Histograma de precios"):
    fig_price_hist = px.histogram(
        car_data, x="price", nbins=50,
        title="Distribución de precios",
        labels={'price': 'Precio (USD)'},
        color_discrete_sequence=[COLOR_SEQ[2]]
    )
    st.plotly_chart(fig_price_hist, use_container_width=True)

st.subheader("🚗 Análisis de Vehículos")

# 2) Scatter: Odómetro vs Precio (más claro)
if st.checkbox("Scatter: Odómetro vs Precio"):
    fig_odo_price = px.scatter(
        car_data, x="odometer", y="price",
        title="Odómetro vs Precio",
        labels={'odometer': 'Odómetro (km)', 'price': 'Precio (USD)'},
        opacity=0.4,
        color_discrete_sequence=[COLOR_SEQ[3]]
    )
    st.plotly_chart(fig_odo_price, use_container_width=True)

# 3) Barras: Cantidad por tipo de vehículo
if st.checkbox("Cantidad por tipo de vehículo"):
    type_counts = car_data['type'].value_counts().reset_index()
    type_counts.columns = ['Tipo de vehículo', 'Cantidad']
    fig_type_bar = px.bar(
        type_counts, x='Tipo de vehículo', y='Cantidad',
        title="Cantidad de anuncios por tipo de vehículo",
        color='Tipo de vehículo',
        color_discrete_sequence=COLOR_SEQ
    )
    st.plotly_chart(fig_type_bar, use_container_width=True)

st.subheader("📅 Análisis Temporal")

# 4) Línea: Precio promedio por año
if st.checkbox("Precio promedio por año"):
    avg_by_year = car_data.groupby('model_year')['price'].mean().reset_index()
    fig_avg_line = px.line(
        avg_by_year, x='model_year', y='price',
        title="Precio promedio por año de modelo",
        labels={'model_year': 'Año del modelo',
                'price': 'Precio promedio (USD)'},
        color_discrete_sequence=[COLOR_SEQ[4]]
    )
    st.plotly_chart(fig_avg_line, use_container_width=True)

st.subheader("🏷️ Análisis por Categorías")


# 5) Análisis extra: cilindros más comprados por década
if st.checkbox("Cilindros más comprados por década"):
    if 'cylinders' in car_data.columns and 'model_year' in car_data.columns:
        car_data['decada'] = (car_data['model_year'] // 10) * 10
        cyl_decade = car_data.groupby(
            ['decada', 'cylinders']).size().reset_index(name='Cantidad')
        fig_cyl_decade = px.bar(
            cyl_decade, x='decada', y='Cantidad', color='cylinders',
            title="Cilindros más comprados por década",
            labels={'decada': 'Década', 'cylinders': 'Cilindros',
                    'Cantidad': 'Cantidad'},
            color_discrete_sequence=COLOR_SEQ
        )
        st.plotly_chart(fig_cyl_decade, use_container_width=True)

# 6) Análisis extra: color más comprado por década
if st.checkbox("Color más comprado por década"):
    if 'paint_color' in car_data.columns and 'model_year' in car_data.columns:
        car_data['decada'] = (car_data['model_year'] // 10) * 10
        color_decade = car_data.groupby(
            ['decada', 'paint_color']).size().reset_index(name='Cantidad')
        fig_color_decade = px.bar(
            color_decade, x='decada', y='Cantidad', color='paint_color',
            title="Color más comprado por década",
            labels={'decada': 'Década', 'paint_color': 'Color',
                    'Cantidad': 'Cantidad'},
            color_discrete_sequence=COLOR_SEQ
        )
        st.plotly_chart(fig_color_decade, use_container_width=True)

# 7) Análisis extra: modelos más y menos comprados
if st.checkbox("Modelos más y menos comprados"):
    possible_model_cols = [c for c in [
        'model', 'model_name'] if c in car_data.columns]
    if possible_model_cols:
        model_col = possible_model_cols[0]
        model_counts = car_data[model_col].value_counts()
        top_models = model_counts.head(10).reset_index()
        top_models.columns = [model_col, 'Cantidad']
        bottom_models = model_counts.tail(10).reset_index()
        bottom_models.columns = [model_col, 'Cantidad']

        st.write("🔝 Top 10 modelos más comprados")
        fig_top_models = px.bar(
            top_models, x=model_col, y='Cantidad',
            title="Top 10 modelos más comprados",
            labels={model_col: 'Modelo', 'Cantidad': 'Cantidad'},
            color=model_col,
            color_discrete_sequence=COLOR_SEQ
        )
        st.plotly_chart(fig_top_models, use_container_width=True)

        st.write("🔻 Top 10 modelos menos comprados")
        fig_bottom_models = px.bar(
            bottom_models, x=model_col, y='Cantidad',
            title="Top 10 modelos menos comprados",
            labels={model_col: 'Modelo', 'Cantidad': 'Cantidad'},
            color=model_col,
            color_discrete_sequence=COLOR_SEQ
        )
        st.plotly_chart(fig_bottom_models, use_container_width=True)

# 8) Distribución de precios por tipo de transmisión
if st.checkbox("Precio promedio por transmisión"):
    if 'transmission' in car_data.columns:
        avg_trans = car_data.groupby('transmission')[
            'price'].mean().reset_index()
        fig_trans = px.bar(
            avg_trans, x='transmission', y='price',
            title="Precio promedio por tipo de transmisión",
            labels={'transmission': 'Transmisión',
                    'price': 'Precio promedio (USD)'},
            color='transmission',
            color_discrete_sequence=COLOR_SEQ
        )
        st.plotly_chart(fig_trans, use_container_width=True)

# 9) Distribución de precios por tipo de combustible)
if st.checkbox("Precio promedio por tipo de combustible"):
    if 'fuel' in car_data.columns:
        avg_fuel = car_data.groupby('fuel')['price'].mean().reset_index()
        fig_fuel = px.bar(
            avg_fuel, x='fuel', y='price',
            title="Precio promedio por tipo de combustible",
            labels={'fuel': 'Combustible', 'price': 'Precio promedio (USD)'},
            color='fuel',
            color_discrete_sequence=COLOR_SEQ
        )
        st.plotly_chart(fig_fuel, use_container_width=True)

# 10) Relación entre cilindros y precio
if st.checkbox("Precio promedio por número de cilindros"):
    if 'cylinders' in car_data.columns:
        avg_cyl = car_data.groupby('cylinders')['price'].mean().reset_index()
        fig_cyl = px.bar(
            avg_cyl, x='cylinders', y='price',
            title="Precio promedio por número de cilindros",
            labels={'cylinders': 'Cilindros',
                    'price': 'Precio promedio (USD)'},
            color='cylinders',
            color_discrete_sequence=COLOR_SEQ
        )
        st.plotly_chart(fig_cyl, use_container_width=True)

# 11) Distribución de colores de vehículos
if st.checkbox("Distribución de colores de vehículos"):
    if 'paint_color' in car_data.columns:
        color_counts = car_data['paint_color'].value_counts().reset_index()
        color_counts.columns = ['Color', 'Cantidad']
        fig_colors = px.bar(
            color_counts, x='Color', y='Cantidad',
            title="Distribución de colores de vehículos",
            color='Color',
            color_discrete_sequence=COLOR_SEQ
        )
        st.plotly_chart(fig_colors, use_container_width=True)

# 12) Precio promedio por tipo de vehiculo
if st.checkbox("Precio promedio por tipo de vehículo"):
    if 'type' in car_data.columns:
        avg_type = car_data.groupby('type')['price'].mean().reset_index()
        fig_type_price = px.bar(
            avg_type, x='type', y='price',
            title="Precio promedio por tipo de vehículo",
            labels={'type': 'Tipo de vehículo',
                    'price': 'Precio promedio (USD)'},
            color='type',
            color_discrete_sequence=COLOR_SEQ
        )
        st.plotly_chart(fig_type_price, use_container_width=True)

# 13) Tendencia de kilometraje por año de modelo
if st.checkbox("Kilometraje promedio por año de modelo"):
    if {'model_year', 'odometer'}.issubset(car_data.columns):
        avg_odo_year = car_data.groupby(
            'model_year')['odometer'].mean().reset_index()
        fig_odo_year = px.line(
            avg_odo_year, x='model_year', y='odometer',
            title="Kilometraje promedio por año de modelo",
            labels={'model_year': 'Año del modelo',
                    'odometer': 'Odómetro promedio (km)'},
            color_discrete_sequence=[COLOR_SEQ[5]]
        )
        st.plotly_chart(fig_odo_year, use_container_width=True)
