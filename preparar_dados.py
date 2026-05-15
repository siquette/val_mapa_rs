import geopandas as gpd
import pandas as pd
from unidecode import unidecode

# Lista das suas cidades
cidades_interesse = [
    "Alegrete", "Alvorada", "Bento Gonçalves", "Cachoeirinha", "Canoas",
    "Capão da Canoa", "Carazinho", "Caxias do Sul", "Cidreira", "Cruz Alta",
    "Erechim", "Esteio", "Flores da Cunha", "Gramado", "Gravataí", "Guaíba",
    "Ijuí", "Imbé", "Jaguarão", "Lajeado", "Marau", "Panambi", "Paraí",
    "Passo Fundo", "Rio Grande", "Santa Cruz do Sul", "Santa Maria",
    "Santo Ângelo", "Santa Rosa", "Santiago", "Sapiranga", "São Borja",
    "São Lourenço do Sul", "São Marcos", "Tramandaí", "Vacaria",
    "Venâncio Aires", "Viamão"
]

print(f"Total de cidades na lista: {len(cidades_interesse)}")

# Download malha municipal RS (IBGE 2022)
print("\nBaixando malha municipal do IBGE...")
url = "https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/UFs/RS/RS_Municipios_2022.zip"
gdf_rs = gpd.read_file(url, engine="pyogrio")

print(f"Total de municípios no RS: {len(gdf_rs)}")

# Matching - tenta com nome exato primeiro
gdf_filtrado = gdf_rs[gdf_rs['NM_MUN'].isin(cidades_interesse)].copy()

# Identifica cidades que não matcharam
cidades_encontradas = gdf_filtrado['NM_MUN'].tolist()
cidades_nao_encontradas = [c for c in cidades_interesse if c not in cidades_encontradas]

if cidades_nao_encontradas:
    print(f"\n⚠️  ATENÇÃO: {len(cidades_nao_encontradas)} cidades não encontradas:")
    for cidade in cidades_nao_encontradas:
        # Tenta match aproximado
        matches = gdf_rs[gdf_rs['NM_MUN'].str.contains(cidade.split()[0], case=False, na=False)]
        if len(matches) > 0:
            print(f"  - '{cidade}' → Possível match: {matches['NM_MUN'].tolist()}")
        else:
            print(f"  - '{cidade}' → Nenhum match encontrado")
    
    print("\n❌ PARE AQUI e corrija os nomes antes de continuar!")
    print("Verifique a lista de municípios do IBGE em:")
    print("https://www.ibge.gov.br/explica/codigos-dos-municipios.php")
    
else:
    print(f"\n✅ Todas as {len(cidades_interesse)} cidades foram encontradas!")
    
    # Simplifica geometria pra performance web
    print("\nSimplificando geometrias...")
    gdf_filtrado = gdf_filtrado.to_crs(epsg=4326)  # WGS84
    gdf_filtrado['geometry'] = gdf_filtrado.simplify(0.001)
    
    # Salva GeoJSON
    print("Salvando GeoJSON...")
    gdf_filtrado[['NM_MUN', 'geometry']].to_file(
        "municipios_rs_38.geojson", 
        driver="GeoJSON"
    )
    
    print("\n✅ Arquivo 'municipios_rs_38.geojson' criado com sucesso!")
    print("\nCidades incluídas:")
    for i, cidade in enumerate(sorted(cidades_encontradas), 1):
        print(f"  {i}. {cidade}")