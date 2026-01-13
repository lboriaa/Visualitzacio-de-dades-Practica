import pandas as pd
import unicodedata
import re

df = pd.read_csv("data/hut_dataset_final.csv", low_memory=False)

# diccionari de normalització
map_tipus = {
    r'\bC\/?\b': 'CARRER',
    r'\bCALLE\b': 'CARRER',
    r'\bCARRER\b': 'CARRER',

    r'\bAV\.?\b': 'AVINGUDA',
    r'\bAVINGUDA\b': 'AVINGUDA',

    r'\bPL\.?\b': 'PLAÇA',
    r'\bPLACA\b': 'PLAÇA',
    r'\bPLAÇA\b': 'PLAÇA',

    r'\bPG\.?\b': 'PASSEIG',
    r'\bPASSEIG\b': 'PASSEIG',

    r'\bPTGE\.?\b': 'PASSATGE',
    r'\bPASSATGE\b': 'PASSATGE',

    r'\bTRAV\.?\b': 'TRAVESSERA',
    r'\bTRAVESSERA\b': 'TRAVESSERA',

    r'G\.V\.': 'GRAN VIA',
    r'\bGV\b': 'GRAN VIA',
    r'\bGRAN VIA\b': 'GRAN VIA',

    r'\bRDA\.?\b': 'RONDA',
    r'\bRONDA\b': 'RONDA',

    r'\bRBLA\b': 'RAMBLA'
}

def normalitza_tipus(text):
    if pd.isna(text):
        return text

    # majúscules
    text = text.upper()

    # eliminar accents (per seguretat)
    text = ''.join(
        c for c in unicodedata.normalize("NFD", text)
        if unicodedata.category(c) != "Mn"
    )

    text = text.strip()

    # aplicar substitucions
    for pattern, replacement in map_tipus.items():
        if re.fullmatch(pattern, text):
            return replacement

    return text  # si no encaixa, el deixem tal qual

# aplicar normalització
df["TIPUS_CARRER"] = df["TIPUS_CARRER"].apply(normalitza_tipus)


df.to_csv(
    "hut_dataset_pas1C_tipus_carrer_normalitzat.csv",
    index=False
)
