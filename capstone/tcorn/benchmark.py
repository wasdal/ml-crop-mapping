"""Official statistics to compare against (IBGE SIDRA). Verify table and category codes before use."""
import pandas as pd
import requests

SIDRA = "https://apisidra.ibge.gov.br/values"


def sidra(table: int, level: str, code: str, variables: str, periods: str, classif: str = "") -> pd.DataFrame:
    """Generic SIDRA query. Example level/code: 'n3'/'51' (state), 'n6'/'in n3 51' (municipalities of MT)."""
    url = f"{SIDRA}/t/{table}/{level}/{code}/v/{variables}/p/{periods}{classif}?formato=json"
    js = requests.get(url, timeout=120).json()
    df = pd.DataFrame(js[1:])
    df.columns = [js[0][c] for c in df.columns]
    return df
