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