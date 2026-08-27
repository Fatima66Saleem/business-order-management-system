import json

# Reads product data from a JSON file and converts it into a
# Python list of dictionaries. Uses try/except so the app doesn't
# crash if the file is missing or the JSON is broken — instead it
# prints a clear error and returns an empty list.
def load_products(file_path):
    try:
        with open(file_path, "r") as file:
            products = json.load(file)
        return products
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return []
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in {file_path}")
        return []
    finally:
        print(f"Finished attempting to load: {file_path}")


# Same idea as load_products, but for customer data.
def load_customers(file_path):
    try:
        with open(file_path, "r") as file:
            customers = json.load(file)
        return customers
    except FileNotFoundError:
        print(f"Error: File not found at {file_path}")
        return []
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in {file_path}")
        return []
    finally:
        print(f"Finished attempting to load: {file_path}")


# Creates the file that writes both customer and product final data,
# instead of writing a separate save function for each.
def save_data(data, file_path):
    with open(file_path, "w") as file:
        json.dump(data, file, indent=4)