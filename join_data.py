import pandas as pd
import glob
import os
import warnings

# Columnes que volem conservar
cols_keep = [
    "N_EXPEDIENT", "DISTRICTE", "NOM_DISTRICTE", "BARRI", "NOM_BARRI", "TIPUS_CARRER", "CARRER", "TIPUS_NUM",
    "NUM1", "LLETRA1", "NUM2", "LLETRA2", "BLOC", "PORTAL", "ESCALA", "PIS", "PORTA",
    "NUMERO_REGISTRE_GENERALITAT", "NUMERO_PLACES", "LONGITUD_X", "LATITUD_Y"
]


def detect_separator(file):
    with open(file, "r", encoding="latin-1") as f:
        first_line = f.readline()
        return ";" if first_line.count(";") > first_line.count(",") else ","


files = glob.glob("data/*.csv")
df_list = []

# Capturar warnings com a errors per poder imprimir el fitxer
warnings.simplefilter("error", category=pd.errors.ParserWarning)

for file in files:
    sep = detect_separator(file)
    try:
        temp = pd.read_csv(file, sep=sep, index_col=False, encoding="utf-8", on_bad_lines="skip")
    except UnicodeDecodeError:
        temp = pd.read_csv(file, sep=sep, index_col=False, encoding="latin-1", on_bad_lines="skip")
    except pd.errors.ParserWarning as w:
        print(f"⚠️ Warning al llegir {file}: {w}")
        continue
    except pd.errors.ParserError as e:
        print(f"❌ Error al llegir {file}: {e}")
        continue

    # ✅ Afegir columnes que falten amb valors buits
    for col in cols_keep:
        if col not in temp.columns:
            temp[col] = pd.NA

    # Ens quedem només amb les columnes que ens interessen
    temp = temp[cols_keep]

    # Unificar NOM_BARRI i BARRI
    if "NOM_BARRI" in temp.columns and "BARRI" not in temp.columns:
        temp = temp.rename(columns={"NOM_BARRI": "BARRI"})
    elif "NOM_BARRI" in temp.columns and "BARRI" in temp.columns:
        temp["BARRI"] = temp["NOM_BARRI"]
        temp = temp.drop(columns=["NOM_BARRI"])

    # Unificar NOM_DISTRICTE i DISTRICTE
    if "NOM_DISTRICTE" in temp.columns and "DISTRICTE" not in temp.columns:
        temp = temp.rename(columns={"NOM_DISTRICTE": "DISTRICTE"})
    elif "NOM_DISTRICTE" in temp.columns and "DISTRICTE" in temp.columns:
        temp["DISTRICTE"] = temp["NOM_DISTRICTE"]
        temp = temp.drop(columns=["NOM_DISTRICTE"])

    # extreure any i trimestre del nom del fitxer
    name = os.path.basename(file)
    parts = name.replace(".csv", "").split("_")
    year = int(parts[0])
    quarter = int(parts[1].replace("T", ""))

    temp["ANY"] = year
    temp["TRIMESTRE"] = quarter
    df_list.append(temp)

df_final = pd.concat(df_list, ignore_index=True)

# ordre final de columnes definitives
final_cols = [
    "N_EXPEDIENT","DISTRICTE","BARRI","TIPUS_CARRER","CARRER","TIPUS_NUM",
    "NUM1","LLETRA1","NUM2","LLETRA2","BLOC","PORTAL","ESCALA","PIS","PORTA",
    "NUMERO_REGISTRE_GENERALITAT","NUMERO_PLACES","LONGITUD_X","LATITUD_Y",
    "ANY","TRIMESTRE"
]

df_final = df_final.reindex(columns=final_cols)

df_final.to_csv("data/hut_dataset_final.csv", index=False, sep=",")
print("✅ Dataset combinat guardat a data/hut_dataset_final.csv")