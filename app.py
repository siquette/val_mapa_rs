import streamlit as st
import geopandas as gpd
import pydeck as pdk
import json

st.set_page_config(
    page_title="Municípios RS",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Carrega dados
@st.cache_data
def load_data():
    gdf = gpd.read_file("municipios_rs_38.geojson")
    return gdf

try:
    gdf = load_data()
    lista_cidades = sorted(gdf['NM_MUN'].tolist())
except FileNotFoundError:
    st.error("❌ Arquivo 'municipios_rs_38.geojson' não encontrado!")
    st.info("Execute primeiro o script 'preparar_dados.py' para gerar os dados.")
    st.stop()

# Sidebar - Controles
st.sidebar.title("🎯 Seleção de Municípios")

modo = st.sidebar.radio(
    "Modo de visualização:",
    [
        "🔴 Destacar selecionados (vermelho)",
        " Mostrar apenas selecionados",
        " Mostrar todos iguais"
    ],
    index=0
)

st.sidebar.markdown("---")

cidades_selecionadas = st.sidebar.multiselect(
    "Selecione os municípios:",
    lista_cidades,
    default=[],
    help="Escolha um ou mais municípios para análise"
)

# Botões úteis
col1, col2 = st.sidebar.columns(2)

if col2.button("Limpar seleção"):
    cidades_selecionadas = []
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.metric("Total de municípios", len(lista_cidades))
st.sidebar.metric("Selecionados", len(cidades_selecionadas))

# Prepara dados para visualização
if " Mostrar apenas" in modo:
    if len(cidades_selecionadas) == 0:
        st.warning("⚠️ Selecione pelo menos um município para visualizar")
        st.stop()
    gdf_vis = gdf[gdf['NM_MUN'].isin(cidades_selecionadas)].copy()
    gdf_vis['cor'] = [[255, 140, 0, 200]] * len(gdf_vis)
    
elif "🔴 Destacar" in modo:
    gdf_vis = gdf.copy()
    gdf_vis['cor'] = gdf_vis['NM_MUN'].apply(
        lambda x: [255, 100, 100, 200] if x in cidades_selecionadas 
        else [150, 180, 150, 130]
    )
    
else:  # Mostrar todos
    gdf_vis = gdf.copy()
    gdf_vis['cor'] = [[150, 180, 150, 130]] * len(gdf_vis)

# Converte geometria para formato pydeck
def geom_to_coordinates(geom):
    if geom.geom_type == 'Polygon':
        return [list(geom.exterior.coords)]
    elif geom.geom_type == 'MultiPolygon':
        return [list(poly.exterior.coords) for poly in geom.geoms]
    else:
        return []

gdf_vis['coordinates'] = gdf_vis['geometry'].apply(geom_to_coordinates)

# Converte para lista de dicts (formato pydeck)
data = gdf_vis[['NM_MUN', 'coordinates', 'cor']].to_dict('records')

# Layer pydeck
layer = pdk.Layer(
    "PolygonLayer",
    data,
    get_polygon="coordinates",
    get_fill_color="cor",
    get_line_color=[50, 50, 50],
    get_line_width=50,
    pickable=True,
    auto_highlight=True,
)

# View state (centro do RS)
view_state = pdk.ViewState(
    latitude=-30.0,
    longitude=-53.0,
    zoom=6.5,
    pitch=0,
    bearing=0
)

# Tooltip
tooltip = {
    "html": "<b style='font-size: 16px;'>{NM_MUN}</b>",
    "style": {
        "backgroundColor": "rgba(0, 0, 0, 0.8)",
        "color": "white",
        "padding": "8px",
        "borderRadius": "4px"
    }
}



r = pdk.Deck(
    layers=[layer],
    initial_view_state=view_state,
    tooltip=tooltip,
    map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
)

# CSS para aumentar altura do mapa
st.markdown("""
    <style>
    /* Força altura do container do mapa */
    [data-testid="stDeckGlJsonChart"] {
        height: 90vh !important;
    }
    [data-testid="stDeckGlJsonChart"] > div {
        height: 90vh !important;
    }
    </style>
""", unsafe_allow_html=True)

st.pydeck_chart(r, use_container_width=True)