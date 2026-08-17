import json

def load_products(file_path):
    with open(file_path, "r") as file:
        products = json.load(file)
    return products

def load_customers(file_path):
    with open(file_path, "r") as file:
        customers = json.load(file)
    return customers

def save_data(data, file_path):
    with open(file_path, "w") as file:
        json.dump(data, file, indent=4)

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