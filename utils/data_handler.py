import json

def load_products(file_path):
    with open(file_path, "r") as file:
        products = json.load(file)
    return products

def load_customers(file_path):
    with open(file_path, "r") as file:
        customers = json.load(file)
    return customers