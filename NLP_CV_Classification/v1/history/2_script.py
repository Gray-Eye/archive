# extraction des 10 premiers produits
# dans un fichier “.csv”,
# contenant pour chaque produit les données suivantes :
#  foodId,
#  label,
#  category,
#  foodContentsLabel,
#  image.



import requests
import csv

def extract_and_save_products(num_products=10, filename="products.csv"):
    """
    Extracts the first 'num_products' from the Edamam Food Database API
    and saves specified information into a CSV file.

    Args:
        num_products (int): The number of products to extract.
        filename (str): The name of the CSV file to save the data to.
    """
    url = "https://api.edamam.com/api/food-database/v2/parser"
    params = {
        "app_id": "e9c4c8cb",
        "app_key": "9c8b807305143fecdecd2c2155091ad4",
        "ingr": "champagne",  # You can change this ingredient
        "nutrition-type": "cooking"
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)
        data = response.json()

        products_data = []
        # Check if 'hints' key exists and is a list
        if 'hints' in data and isinstance(data['hints'], list):
            for i, hint in enumerate(data['hints']):
                if i >= num_products:
                    break  # Stop after extracting the desired number of products

                food = hint.get('food', {})
                product_info = {
                    'foodId': food.get('foodId', 'N/A'),
                    'label': food.get('label', 'N/A'),
                    'category': food.get('category', 'N/A'),
                    'foodContentsLabel': food.get('foodContentsLabel', 'N/A'),
                    'image': food.get('image', 'N/A')
                }
                products_data.append(product_info)
        else:
            print("No 'hints' found in the API response or it's not a list.")
            return

        # Define the CSV header
        fieldnames = ['foodId', 'label', 'category', 'foodContentsLabel', 'image']

        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()  # Write the header row
            for product in products_data:
                writer.writerow(product)

        print(f"Successfully extracted {len(products_data)} products to {filename}")

    except requests.exceptions.RequestException as e:
        print(f"An error occurred during the API request: {e}")
    except ValueError as e:
        print(f"Error decoding JSON response: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

# Call the function to extract and save the data
extract_and_save_products(num_products=10, filename="champagne_products.csv")
