import pytest


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if "nltk" in item.nodeid or "albumentations" in item.nodeid:
            item.add_marker(pytest.mark.skip(reason="Optional dependency not installed"))
