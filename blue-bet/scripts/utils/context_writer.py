import io
import pandas as pd
from pathlib import Path


def df_to_markdown(df: pd.DataFrame, name: str, path: Path):
    buffer = io.StringIO()
    df.info(buf=buffer)
    info_string = buffer.getvalue()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# {name} Info\n\n```text\n{info_string}\n```\n")
