import pandas as pd
import unicodedata
import re

# =========================
# 1. CARREGAR DATASET
# =========================
df = pd.read_csv("preu_mitja_lloguer_barri.csv")

# =========================
# 2. FILTRAR NOMÉS BARRIS
# =========================
df = df[df["Tipus de territori"] == "Barri"].copy()

# =========================
# 3. SELECCIONAR ANYS 2018–2025
# =========================
anys = [str(any) for any in range(2018, 2026)]
columnes = ["Territori"] + anys
df = df[columnes]

# =========================
# 4. PASSAR A FORMAT LLARG
# =========================
df = df.melt(
    id_vars="Territori",
    value_vars=anys,
    var_name="ANY",
    value_name="PREU_LLOGUER_MITJA"
)

# =========================
# 5. NETEJAR TIPUS DE DADES
# =========================
df["ANY"] = df["ANY"].astype(int)
df["PREU_LLOGUER_MITJA"] = pd.to_numeric(
    df["PREU_LLOGUER_MITJA"],
    errors="coerce"
)

# =========================
# 6. FUNCIÓ NORMALITZAR BARRI
# =========================
def normalitza_barri(text):
    if pd.isna(text):
        return text

    # 1. Majúscules
    text = text.upper()

    # 2. Eliminar accents
    text = ''.join(
        c for c in unicodedata.normalize("NFD", text)
        if unicodedata.category(c) != "Mn"
    )

    # 3. Eliminar text entre parèntesis
    text = re.sub(r"\(.*?\)", "", text)

    # 5. Netejar espais duplicats
    text = re.sub(r"\s+", " ", text).strip()

    return text


# =========================
# 7. APLICAR NORMALITZACIÓ
# =========================
df["BARRI"] = df["Territori"].apply(normalitza_barri)

# =========================
# 8. REORDENAR COLUMNES
# =========================
df = df[["BARRI", "ANY", "PREU_LLOGUER_MITJA"]]

# =========================
# 9. GUARDAR DATASET FINAL
# =========================
df.to_csv(
    "lloguer_barri_2018_2025.csv",
    index=False
)

print("✔ Dataset creat correctament: lloguer_barri_2018_2025.csv")
