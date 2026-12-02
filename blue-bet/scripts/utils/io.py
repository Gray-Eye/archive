from pathlib import Path
import pandas as pd


def read_df(path: Path) -> pd.DataFrame:
    ext = path.suffix.lower()
    if ext == ".csv":
        return pd.read_csv(path)
    elif ext in (".xlsx", ".xls"):
        return pd.read_excel(path)
    else:
        raise ValueError(f"Unsupported format: {ext}")


def write_df(df: pd.DataFrame, path: Path, index: bool = False):
    ext = path.suffix.lower()
    path.parent.mkdir(parents=True, exist_ok=True)
    if ext == ".csv":
        df.to_csv(path, index=index)
    elif ext in (".xlsx", ".xls"):
        df.to_excel(path, index=index)
    else:
        raise ValueError(f"Unsupported format: {ext}")
