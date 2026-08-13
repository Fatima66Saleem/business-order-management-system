import os
from models.product import Product
from models.customer import Customer
from models.order_item import OrderItem
from models.order import Order
from utils.data_handler import load_products, load_customers, save_data
from utils.data_cleaner import (
    clean_product,
    clean_customer,
    remove_duplicate_products,
    remove_duplicate_customers,
    is_valid_email,
    is_valid_phone,
    is_valid_name
)
from services.business_logic import (
    search_by_name,
    search_by_category,
    get_out_of_stock_products,
    calculate_total_inventory_value,
    filter_by_price_range,
    find_customer_by_id,
    find_customer_by_name,
    find_product_by_id,
    get_all_categories
)

if os.path.exists("data/cleaned_products.json"):
    final_products = load_products("data/cleaned_products.json")
else:
    products = load_products("data/products.json")
    cleaned_products = []
    for p in products:
        cleaned_products.append(clean_product(p))
    final_products = remove_duplicate_products(cleaned_products)
    save_data(final_products, "data/cleaned_products.json")

if os.path.exists("data/cleaned_customers.json"):
    final_customers = load_customers("data/cleaned_customers.json")
else:
    customers = load_customers("data/customers.json")
    cleaned_customers = []
    for c in customers:
        cleaned_customers.append(clean_customer(c))
    final_customers = remove_duplicate_customers(cleaned_customers)
    save_data(final_customers, "data/cleaned_customers.json")

def show_menu():
    print("\n" + "=" * 40)
    print("   BUSINESS ORDER MANAGEMENT SYSTEM")
    print("=" * 40)
    print("1. View all products")
    print("2. Search product by name")
    print("3. Search product by category")
    print("4. View out-of-stock products")
    print("5. View total inventory value")
    print("6. Create new order")
    print("7. Exit")
    print("=" * 40)


def display_products(products):
    if not products:
        print("\nNo products found.\n")
        return
    print("\n" + "-" * 60)
    print(f"{'ID':<6}{'Name':<28}{'Category':<18}{'Price':<10}{'Stock'}")
    print("-" * 60)
    for p in products:
        print(f"{p['product_id']:<6}{p['name']:<28}{p['category']:<18}Rs.{p['price']:<7}{p['quantity']}")
    print("-" * 60 + "\n")


def add_new_customer():
    print("\n--- New Customer Registration ---")

    while True:
        name = input("Enter customer name: ")
        if is_valid_name(name):
            break
        print("Name cannot be empty. Please try again.")

    while True:
        email = input("Enter email: ")
        if is_valid_email(email):
            break
        print("Invalid email format. Please try again.")

    while True:
        phone = input("Enter phone (10-11 digits): ")
        if is_valid_phone(phone):
            break
        print("Invalid phone number. Please enter digits only (10-11 digits).")

    address = input("Enter address: ")

    new_id = "C" + str(len(final_customers) + 1).zfill(3)

    new_customer = {
        "customer_id": new_id,
        "customer_name": name,
        "email": email,
        "phone": phone,
        "address": address
    }

    final_customers.append(new_customer)
    save_data(final_customers, "data/cleaned_customers.json")
    print(f"\nNew customer '{name}' registered successfully with ID: {new_id}")
    print("----------------------------------\n")
    return new_customer


def get_customer_for_order():
    print("\n--- Create New Order ---")
    name_input = input("Enter your name: ")
    matches = find_customer_by_name(final_customers, name_input)

    if len(matches) == 1:
        print(f"Welcome back, {matches[0]['customer_name']}!")
        return matches[0]

    elif len(matches) > 1:
        print("Multiple customers found with that name:")
        for i, c in enumerate(matches, start=1):
            print(f"{i}. {c['customer_name']} | {c['phone']} | {c['address']}")
        choice = input("Select a number, or type 'new' if none of these are you: ")

        if choice.lower() == "new":
            return add_new_customer()
        elif choice.isdigit() and 1 <= int(choice) <= len(matches):
            return matches[int(choice) - 1]
        else:
            print("Invalid choice. Order cancelled.\n")
            return None

    else:
        print("No matching customer found.")
        add_new = input("Add as new customer? (yes/no): ")
        if add_new.lower() == "yes":
            return add_new_customer()
        else:
            print("Order cancelled.\n")
            return None


def create_order():
    customer_data = get_customer_for_order()

    if customer_data is None:
        return

    order = Order("O" + str(len(final_customers) + 1), customer_data)

    display_products(final_products)

    while True:
        product_id = input("Enter product ID (or 'done' to finish): ")

        if product_id.lower() == "done":
            break

        product_data = find_product_by_id(final_products, product_id)

        if product_data is None:
            print("Product not found. Try again.")
            continue

        quantity_input = input("Enter quantity: ")

        if not quantity_input.isdigit():
            print("Invalid quantity. Please enter a number.")
            continue

        quantity = int(quantity_input)

        if quantity <= 0:
            print("Quantity must be greater than zero.")
            continue

        if quantity > product_data["quantity"]:
            print(f"Not enough stock. Only {product_data['quantity']} available.")
            continue

        order.add_item(OrderItem(product_data, quantity))
        print(f"Added {quantity} x {product_data['name']} to order.\n")

    if len(order.items) == 0:
        print("No items were added. Order cancelled.\n")
        return

    order.print_summary()


def run_app():
    while True:
        show_menu()
        choice = input("Enter your choice: ")

        if choice == "1":
            display_products(final_products)

        elif choice == "2":
            search_term = input("Enter product name to search: ")
            results = search_by_name(final_products, search_term)
            display_products(results)

        elif choice == "3":
            categories = get_all_categories(final_products)
            print("\nAvailable Categories:")
            for i, cat in enumerate(categories, start=1):
                print(f"{i}. {cat}")
            cat_choice = input("Enter category number: ")

            if cat_choice.isdigit() and 1 <= int(cat_choice) <= len(categories):
                selected_category = categories[int(cat_choice) - 1]
                results = search_by_category(final_products, selected_category)
                display_products(results)
            else:
                print("Invalid choice.")

        elif choice == "4":
            out_of_stock = get_out_of_stock_products(final_products)
            display_products(out_of_stock)

        elif choice == "5":
            total = calculate_total_inventory_value(final_products)
            print(f"\nTotal inventory value: Rs. {total}\n")

        elif choice == "6":
            create_order()

        elif choice == "7":
            print("\nExiting... Goodbye!\n")
            break

        else:
            print("Invalid choice, please try again.")


run_app()