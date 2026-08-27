import os

# --- Model imports ---
from models.order_item import OrderItem
from models.order import Order

# --- File handling functions ---
from utils.data_handler import load_products, load_customers, save_data

# --- Data cleaning and validation functions ---
from utils.data_cleaner import (
    clean_product,
    clean_customer,
    remove_duplicate_products,
    remove_duplicate_customers,
    is_valid_email,
    is_valid_phone,
    is_valid_name
)

# --- Business logic functions ---
from services.business_logic import (
    search_by_name,
    search_by_category,
    get_out_of_stock_products,
    calculate_total_inventory_value,
    filter_by_price_range,
    find_customer_by_name,
    find_product_by_id,
    get_all_categories,
    get_low_stock_products,
    get_category_counts
)

# --- External API integration ---
from api.external_api import get_usd_to_pkr_rate, get_city_info

# ==========================================================
# DATA LOADING
# If cleaned files already exist, load from them directly
# (so previously added customers/products are not lost).
# Otherwise, load raw data, clean it, and save the output.
# ==========================================================

# Check if cleaned products file already exists
if os.path.exists("data/cleaned_products.json"):
    final_products = load_products("data/cleaned_products.json")
else:
    # First run — load raw data, clean every product, remove
    # duplicates, then save the result to the cleaned file
    products = load_products("data/products.json")
    cleaned_products = []
    for p in products:
        cleaned_products.append(clean_product(p))
    final_products = remove_duplicate_products(cleaned_products)
    save_data(final_products, "data/cleaned_products.json")

# Same idea, but for customers
if os.path.exists("data/cleaned_customers.json"):
    final_customers = load_customers("data/cleaned_customers.json")
else:
    customers = load_customers("data/customers.json")
    cleaned_customers = []
    for c in customers:
        cleaned_customers.append(clean_customer(c))
    final_customers = remove_duplicate_customers(cleaned_customers)
    save_data(final_customers, "data/cleaned_customers.json")


# ==========================================================
# DISPLAY HELPERS
# ==========================================================

def show_menu():
    """Print the main menu options."""
    print("\n" + "=" * 45)
    print("     BUSINESS ORDER MANAGEMENT SYSTEM")
    print("=" * 45)
    print(" 1. View all products")
    print(" 2. Search product by name")
    print(" 3. Search product by category")
    print(" 4. View out-of-stock products")
    print(" 5. View total inventory value")
    print(" 6. Create new order")
    print(" 7. View low-stock products")
    print(" 8. View product counts by category")
    print(" 9. View product price in USD")
    print("10. View order history")
    print("11. Search products by price range")
    print("12. Exit")
    print("=" * 45)

def display_products(products):
    """Print a list of products in a readable table format."""
    # If the list is empty, say so and stop here
    if not products:
        print("\nNo products found.\n")
        return

    # Print a header row, then one row per product, using fixed
    # column widths (:<6, :<28, etc.) so everything lines up
    print("\n" + "-" * 65)
    print(f"{'ID':<6}{'Name':<28}{'Category':<18}{'Price':<10}{'Stock'}")
    print("-" * 65)
    for p in products:
        print(f"{p['product_id']:<6}{p['name']:<28}{p['category']:<18}Rs.{p['price']:<9}{p['quantity']}")
    print("-" * 65 + "\n")


# ==========================================================
# CUSTOMER HANDLING
# ==========================================================

def add_new_customer():
    # Registers a new customer with validated input and a
    # system-generated ID, then saves it to file.
    print("\n--- New Customer Registration ---")

    # Keep asking until a valid name is entered
    while True:
        name = input("Enter customer name: ")
        if is_valid_name(name):
            break
        print("Name cannot be empty. Please try again.")

    # Keep asking until a valid email is entered
    while True:
        email = input("Enter email: ")
        if is_valid_email(email):
            break
        print("Invalid email format. Please try again.")

    # Keep asking until a valid phone number is entered
    while True:
        phone = input("Enter phone (10-11 digits): ")
        if is_valid_phone(phone):
            break
        print("Invalid phone number. Please enter digits only (10-11 digits).")

    # Ask for the city and try to verify it using the location API
    address = input("Enter your city: ")
    city_info = get_city_info(address)

    if city_info is None:
        print(f"Could not verify '{address}' as a recognized city. Saving address as entered.\n")
    else:
        print(f"Location confirmed: {city_info['name']}, {city_info['country']}\n")

    # Generate a unique ID automatically instead of asking the user
    new_id = "C" + str(len(final_customers) + 1).zfill(3)

    new_customer = {
        "customer_id": new_id,
        "customer_name": name,
        "email": email,
        "phone": phone,
        "address": address
    }

    # Add the new customer to the in-memory list and save to file
    final_customers.append(new_customer)
    save_data(final_customers, "data/cleaned_customers.json")

    print(f"\nNew customer '{name}' registered successfully with ID: {new_id}")
    print("-" * 40 + "\n")
    return new_customer


def get_customer_for_order():
    """
    Ask for the customer's name and find a match.
    Handles three cases: one match, multiple matches, or no match.
    """
    print("\n--- Create New Order ---")
    name_input = input("Enter your name: ")
    matches = find_customer_by_name(final_customers, name_input)

    # Case 1: exactly one match — use it directly
    if len(matches) == 1:
        print(f"Welcome back, {matches[0]['customer_name']}!")
        return matches[0]

    # Case 2: more than one match — show them and let the user pick,
    # or register as a new customer if none of them are correct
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

    # Case 3: no match at all — offer to register as a new customer
    else:
        print("No matching customer found.")
        add_new = input("Add as new customer? (yes/no): ")
        if add_new.lower() == "yes":
            return add_new_customer()
        else:
            print("Order cancelled.\n")
            return None


# ==========================================================
# ORDER CREATION
# ==========================================================

def save_order_to_history(order):
    """Append a completed order to the persistent order history file."""
    # Load existing orders if the file exists, otherwise start fresh
    if os.path.exists("data/orders.json"):
        all_orders = load_products("data/orders.json")
    else:
        all_orders = []

    # Add this order (converted to a dictionary) and save the full list
    all_orders.append(order.to_dict())
    save_data(all_orders, "data/orders.json")


def create_order():
    """Handle the full order creation flow: customer lookup, item selection, summary."""
    customer_data = get_customer_for_order()

    # Stop here if no customer was found/created
    if customer_data is None:
        return

    order = Order(get_next_order_id(), customer_data)

    display_products(final_products)

    # Keep adding items until the customer types "done"
    while True:
        product_id = input("Enter product ID (or 'done' to finish): ")

        if product_id.lower() == "done":
            break

        product_data = find_product_by_id(final_products, product_id)

        if product_data is None:
            print("Product not found. Try again.")
            continue

        # Block ordering products with an invalid (zero) price
        if product_data["price"] <= 0:
            print(f"Sorry, '{product_data['name']}' is currently unavailable for ordering due to a pricing issue. Please contact us directly for this item.")
            continue

        quantity_input = input("Enter quantity: ")

        # Must be a whole number
        if not quantity_input.isdigit():
            print("Invalid quantity. Please enter a number.")
            continue

        quantity = int(quantity_input)

        # Must be greater than zero
        if quantity <= 0:
            print("Quantity must be greater than zero.")
            continue

        # Can't order more than what's in stock
        if quantity > product_data["quantity"]:
            print(f"Not enough stock. Only {product_data['quantity']} available.")
            continue

        # Optional note for this item (e.g. a letter on a keychain)
        customization = input("Any customization for this item (e.g. specific letter, color, message)? Leave blank if none: ").strip()
        if customization == "":
            customization = None

        order.add_item(OrderItem(product_data, quantity, customization))
        print(f"Added {quantity} x {product_data['name']} to order.\n")

    # If the customer typed "done" without adding anything, cancel
    if len(order.items) == 0:
        print("No items were added. Order cancelled.\n")
        return

    order.print_summary()
    save_order_to_history(order)


# ==========================================================
# EXTERNAL API FEATURES
# ==========================================================

def show_price_in_usd():
    """
    Look up a product and show its price converted to USD,
    using a live exchange rate fetched from an external API.
    """
    display_products(final_products)
    product_id = input("Enter product ID: ")
    product_data = find_product_by_id(final_products, product_id)

    if product_data is None:
        print("Product not found.\n")
        return

    if product_data["price"] <= 0:
        print("This product does not have a valid price to convert.\n")
        return

    # Get the current exchange rate from the API
    rate = get_usd_to_pkr_rate()

    # If the API failed (no internet, server error, etc.), stop gracefully
    if rate is None:
        print("Could not fetch the exchange rate right now. Please try again later.\n")
        return

    usd_price = product_data["price"] / rate

    print(f"\n{product_data['name']}")
    print(f"Price in PKR: Rs. {product_data['price']}")
    print(f"Current rate: 1 USD = {rate} PKR")
    print(f"Price in USD: ${usd_price:.2f}\n")

def get_next_order_id():
    """
    Looks at existing saved orders and returns the next available
    order ID (e.g. if the highest existing order is O9, returns O10).
    """
    if not os.path.exists("data/orders.json"):
        return "O1"

    all_orders = load_products("data/orders.json")

    if not all_orders:
        return "O1"

    # Extract the numeric part of each order_id (e.g. "O9" -> 9)
    numbers = []
    for o in all_orders:
        order_id = o["order_id"]
        number_part = order_id[1:]   # removes the leading "O"
        if number_part.isdigit():
            numbers.append(int(number_part))

    if not numbers:
        return "O1"

    next_number = max(numbers) + 1
    return f"O{next_number}"
# ==========================================================
# ORDER HISTORY
# ==========================================================

def show_order_history():
    """Display all previously saved orders from data/orders.json."""
    # No orders file yet means no orders have been placed
    if not os.path.exists("data/orders.json"):
        print("\nNo orders have been placed yet.\n")
        return

    all_orders = load_products("data/orders.json")

    if not all_orders:
        print("\nNo orders have been placed yet.\n")
        return

    print("\n" + "=" * 45)
    print("             ORDER HISTORY")
    print("=" * 45)

    # Loop through every saved order, then every item inside it
    for o in all_orders:
        print(f"Order ID: {o['order_id']} | Customer: {o['customer_name']}")
        for item in o["items"]:
            line = f"   {item['product_name']} x {item['quantity']} = Rs. {item['item_total']}"
            if item.get("customization"):
                line += f" (Customization: {item['customization']})"
            print(line)
        print(f"   Subtotal: Rs. {o['subtotal']} | Discount: Rs. {o['discount']} | Total: Rs. {o['total']}")
        print("-" * 45)
    print()


# ==========================================================
# MAIN APPLICATION LOOP
# ==========================================================

def run_app():
    """Main menu loop — keeps running until the user chooses to exit."""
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
            # Show categories as a numbered list so the user can
            # pick one instead of typing it out exactly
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
            low_stock = get_low_stock_products(final_products)
            display_products(low_stock)

        elif choice == "8":
            counts = get_category_counts(final_products)
            print("\n--- Product Counts by Category ---")
            for category, count in counts.items():
                print(f"{category}: {count}")
            print()

        elif choice == "9":
            show_price_in_usd()

        elif choice == "10":
            show_order_history()

        elif choice == "11":
            min_input = input("Enter minimum price: ")
            max_input = input("Enter maximum price: ")

            if not min_input.replace(".", "", 1).isdigit() or not max_input.replace(".", "", 1).isdigit():
                print("Please enter valid numbers for both prices.")
            else:
                min_price = float(min_input)
                max_price = float(max_input)
                results = filter_by_price_range(final_products, min_price, max_price)
                display_products(results)

        elif choice == "12":
            print("\nExiting... Goodbye!\n")
            break # loop end

        else:
            print("Invalid choice, please try again.")


# Actually start the application — without this line, nothing would run
run_app()