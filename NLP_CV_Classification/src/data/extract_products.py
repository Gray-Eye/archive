import csv
import os

import requests


def extract_and_save_products(
    num_products: int = 10,
    filename: str = "champagne_products.csv",
    ingredient: str = "champagne",
) -> None:
    app_id = os.environ.get("EDAMAM_APP_ID")
    app_key = os.environ.get("EDAMAM_APP_KEY")
    if not app_id or not app_key:
        print("Error: Set EDAMAM_APP_ID and EDAMAM_APP_KEY environment variables")
        return
    url = "https://api.edamam.com/api/food-database/v2/parser"
    params = {
        "app_id": app_id,
        "app_key": app_key,
        "ingr": ingredient,
        "nutrition-type": "cooking",
    }
    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        products = []
        hints = data.get("hints", [])
        for i, hint in enumerate(hints):
            if i >= num_products:
                break
            food = hint.get("food", {})
            products.append({
                "foodId": food.get("foodId", "N/A"),
                "label": food.get("label", "N/A"),
                "category": food.get("category", "N/A"),
                "foodContentsLabel": food.get("foodContentsLabel", "N/A"),
                "image": food.get("image", "N/A"),
            })
        fieldnames = ["foodId", "label", "category", "foodContentsLabel", "image"]
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(products)
        print(f"Saved {len(products)} products to {filename}")
    except requests.exceptions.RequestException as e:
        print(f"API request failed: {e}")
    except ValueError as e:
        print(f"JSON decode error: {e}")
