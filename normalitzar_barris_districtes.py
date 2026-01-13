import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from unidecode import unidecode
import fiona

def normalitza_text(x):
    if pd.isna(x):
        return x
    return unidecode(x).upper().strip()


df = pd.read_csv(
    "hut_dataset_pas1C_tipus_carrer_normalitzat.csv",
    low_memory=False
)

# Exemple: convertir les columnes de string amb coma a float
df["LONGITUD_X"] = df["LONGITUD_X"].str.replace(',', '.').astype(float)
df["LATITUD_Y"] = df["LATITUD_Y"].str.replace(',', '.').astype(float)

geometry = [
    Point(xy) for xy in zip(df["LONGITUD_X"], df["LATITUD_Y"])
]

gdf = gpd.GeoDataFrame(
    df,
    geometry=geometry,
    crs="EPSG:4326"
)

with fiona.open("data/barris_districtes_bcn/0301040100_Barris_UNITATS_ADM.shp", encoding="utf-8") as src:
    barris = gpd.GeoDataFrame.from_features(src, crs=src.crs)

with fiona.open("data/barris_districtes_bcn/0301040100_Districtes_UNITATS_ADM.shp", encoding="utf-8") as src:
    districtes = gpd.GeoDataFrame.from_features(src, crs=src.crs)

# Reprojectar barris i districtes a EPSG:4326
barris = barris.to_crs("EPSG:4326")
districtes = districtes.to_crs("EPSG:4326")


# Primer unió amb els barris
gdf_barris = gpd.sjoin(
    gdf,
    barris[["NOM", "geometry"]].rename(columns={"NOM": "Barri"}),
    how="left",
    predicate="intersects"
)

if "index_right" in gdf_barris.columns:
    gdf_barris = gdf_barris.drop(columns=["index_right"])

# Després unió amb els districtes
gdf_barris_districtes = gpd.sjoin(
    gdf_barris,
    districtes[["NOM", "geometry"]].rename(columns={"NOM": "Districte"}),
    how="left",
    predicate="intersects"
)

if "index_right" in gdf_barris_districtes.columns:
    gdf_barris_districtes = gdf_barris_districtes.drop(columns=["index_right"])

# Combinar columnes
gdf_barris_districtes["DISTRICTE"] = gdf_barris_districtes["DISTRICTE"].combine_first(
    gdf_barris_districtes["Districte"]
)

# Opcional: eliminar la columna temporal "Districte"
gdf_barris_districtes = gdf_barris_districtes.drop(columns=["Districte"])

# Combinar columnes
gdf_barris_districtes["BARRI"] = gdf_barris_districtes["BARRI"].combine_first(
    gdf_barris_districtes["Barri"]
)

# Opcional: eliminar la columna temporal "Districte"
gdf_barris_districtes = gdf_barris_districtes.drop(columns=["Barri"])

# Normalitzar noms de barri i districte
gdf_barris_districtes["BARRI"] = gdf_barris_districtes["BARRI"].apply(normalitza_text)
gdf_barris_districtes["DISTRICTE"] = gdf_barris_districtes["DISTRICTE"].apply(normalitza_text)

# Normalització específica de districtes i barris
gdf_barris_districtes["DISTRICTE"] = gdf_barris_districtes["DISTRICTE"].replace({
    "EIXAMPLE": "L'EIXAMPLE"
})
gdf_barris_districtes["BARRI"] = gdf_barris_districtes["BARRI"].replace({
    "EL POBLE SEC": "EL POBLE-SEC"
})


gdf_barris_districtes.to_csv(
    "hut_dataset_pas2_amb_barris.csv",
    index=False
)


