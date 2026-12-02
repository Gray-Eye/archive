import sys
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC.parent))

spec = importlib.util.spec_from_file_location("cv_data", SRC / "cv_pipeline" / "data.py")
cv_data = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cv_data)

spec2 = importlib.util.spec_from_file_location("extract", SRC / "data" / "extract_products.py")
extract_mod = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(extract_mod)


class TestExtractMainCategory:
    def test_extracts_top_level(self):
        result = cv_data.extract_main_category('["Food >> Beverages >> Wine"]')
        assert result == "Food"

    def test_returns_unknown_for_bad_input(self):
        assert cv_data.extract_main_category("") == "Unknown"


class TestCreateTrainValTestSplit:
    def test_creates_three_splits(self):
        df = pd.DataFrame({
            "image": [f"img_{i}.jpg" for i in range(100)],
            "target": [i % 3 for i in range(100)],
        })
        train, val, test = cv_data.create_train_val_test_split(df)
        assert len(train) > 0
        assert len(val) > 0
        assert len(test) > 0
        assert len(train) + len(val) + len(test) == 100

    def test_class_distribution_preserved(self):
        df = pd.DataFrame({
            "image": [f"img_{i}.jpg" for i in range(100)],
            "target": [0] * 50 + [1] * 50,
        })
        train, val, test = cv_data.create_train_val_test_split(df)
        assert abs(len(train[train["target"] == 0]) / len(train) - 0.5) < 0.05


class TestExtractAndSaveProducts:
    def test_requires_env_vars(self, monkeypatch):
        monkeypatch.delenv("EDAMAM_APP_ID", raising=False)
        monkeypatch.delenv("EDAMAM_APP_KEY", raising=False)
        result = extract_mod.extract_and_save_products()
        assert result is None
