# AI Usage Documentation

This document explains where and how I used AI assistance (Claude) during the development of this project, as required by the assignment.

## How I used AI

I used AI mainly as a learning, design, and debugging assistant to understand Python concepts, plan the web application, and investigate issues. I reviewed the generated suggestions, adapted them to this project, tested the changes, and fixed issues as they came up. When I didn't understand something, I asked for a simpler explanation before moving forward.

## Key situations where I used AI

**1. Understanding OOP concepts (composition vs inheritance)**
I asked why the `Order` class stores a `Customer` object instead of inheriting from `Customer`. AI explained the difference between "is-a" (inheritance) and "has-a" (composition) relationships. I understood that an Order is not a type of Customer, so composition was the correct choice.

**2. Debugging dictionary vs object access**
After connecting real JSON data to my `Order` and `OrderItem` classes, I got an `AttributeError: 'dict' object has no attribute 'customer_name'`. I asked AI to help debug it. I learned that dictionaries are accessed with `dict["key"]`, while objects are accessed with `object.attribute`. I fixed `order.py` and `order_item.py` to use dictionary access since I was working with raw JSON data, not full class objects.

**3. Data cleaning logic**
I asked how to safely convert invalid price/quantity values (like `"abc"` or empty strings) into usable numbers without crashing. AI explained `try/except` with `ValueError` and `TypeError`, and I implemented `clean_price()` and `clean_quantity()` myself with a default fallback value.

**4. Data persistence bug**
I noticed that a newly added customer disappeared after restarting the app. I identified the issue myself — the app was always reloading from the raw `customers.json` instead of the saved cleaned file. AI helped me implement a fix using `os.path.exists()` to load from the cleaned file if it already exists.

**5. Input validation and duplicate ID prevention**
I raised the concern that a new customer might accidentally be given an ID that already exists if entered manually. AI suggested generating the ID automatically instead of asking the user for one, which I implemented.

**6. Low stock vs out of stock logic**
I asked why a product with 0 quantity showed up in "out of stock" but not in "low stock". I understood after discussion that these are intentionally separate categories — out of stock means quantity is exactly 0, while low stock means quantity is above 0 but below a threshold.

**7. External API integration**
I asked for guidance on how to call an external API safely (handling network errors and unexpected response formats). I initially implemented an exchange rate API to show a product's price in USD. I later asked whether a location-based API would be more directly tied to the business (customer registration), and decided to add a second API — city verification during customer registration — while keeping the exchange rate feature as well, since both serve a genuine, separate purpose.

**8. Static and class methods**
I asked why `@staticmethod` doesn't take `self`. AI explained that static methods aren't tied to any particular object, unlike instance methods. I also asked directly why static/class methods were needed at all when the rest of the application works with dictionaries instead of Product objects. I understood that these methods (`calculate_discounted_price` and `from_dict`) are included to demonstrate the concept as required by the assignment, and I can explain where each would genuinely be used if the app were fully object-oriented.

**9. Zero-price product order bug**
I identified myself that a product with an invalid price of 0 could still be added to an order for free, which didn't make business sense. AI helped me add a validation check to block ordering products with an invalid price.

**10. Order history persistence**
I asked whether completed orders could be saved so the business owner has a record of past orders. AI helped me add an `Order.to_dict()` method and a function to append each completed order to `data/orders.json`, plus a menu option to view order history.

**11. Item customization**
I raised the idea that certain products (like alphabet keychains or bouquets with a message) might need a customer-specified detail. AI helped me add an optional `customization` field to `OrderItem`, shown in both the order summary and order history when provided.

**12. Understanding parameter flow and return values**
I asked for a detailed walkthrough of how values move through the application — where a function's parameters come from, where a `return` value goes, and how it's used by the calling code. This helped me trace the full flow for functions like `find_product_by_id`, `get_customer_for_order`, and `save_order_to_history`.

**13. MySQL and SQLAlchemy setup**
For the next phase of the project (persisting data in a real database instead of JSON files), I asked AI to explain what SQLAlchemy actually is and how it differs from MySQL itself. I learned that MySQL is the database engine that stores data on disk, while SQLAlchemy is a Python library (an ORM) that maps my Python classes to database tables and generates the SQL behind the scenes. AI walked me through installing MySQL Server and MySQL Workbench, and guided me through each installer screen.

**14. Understanding SQLAlchemy code line by line**
I asked AI to explain, line by line, what each part of the `database.py` and `db_models.py` files does — including what `sqlalchemy.orm` means, what `create_engine` and `sessionmaker` do, and why `Column`/`relationship` are used to define table structure and foreign keys. I asked for these explanations before writing any code myself, since I wanted to understand the concepts rather than just copy them.

**15. Redesigning primary keys to match business IDs**
My first version of the SQLAlchemy models used auto-incrementing integer IDs. After discussing my actual JSON data (which uses IDs like `P001`, `C001`, `O9`), AI pointed out this mismatch and helped me redesign the models to use the existing business IDs as primary keys instead, which required dropping and recreating the tables.

**16. Data migration script and foreign key order**
I asked AI to help write a script to migrate my cleaned JSON data into MySQL. I asked specifically why products and customers had to be committed to the database before orders could be inserted — I learned this is because of foreign key constraints: MySQL checks that a referenced row (like a customer) already exists in the database, not just in memory, before allowing an order to reference it.

**17. Debugging a MySQL access denied error**
After moving my database password into a `.env` file for security, I got an "Access denied" error when connecting to MySQL. I debugged this together with AI — we checked the `.env` file format and confirmed the password was correct, and I found the root cause myself was close by: AI identified that I had imported `load_dotenv` but never actually called it, so the password was never being read from the file.

**18. Securing credentials before pushing to GitHub**
Before pushing this project to my GitHub repository, I asked AI about the fact that my database password was hardcoded in `database.py`. AI explained why this is a bad practice even for a private repo, and helped me move the password into a `.env` file (excluded from Git via `.gitignore`), with a `.env.example` template committed instead so the setup steps are documented without exposing the real password.

**19. Replacing the command-line interface with a web application**
I asked AI to compare the old CLI menu features with the customer shop, admin dashboard, and FastAPI backend. This helped identify which workflows belonged to customers and which belonged to administrators. The legacy CLI entrypoint was removed after its supported features were represented in the web application.

**20. Customer reviews and ratings**
I asked AI how to let real customers submit reviews instead of displaying fabricated testimonials. AI helped design a `reviews` table linked to `customers`, API validation for registered Customer IDs, and customer/admin interfaces that calculate and display the live average rating.

**21. Product customization workflow**
I asked AI to replace browser prompt dialogs with a proper customization form. The resulting workflow lets customers add colour/theme, name or initials, a personal message, and extra instructions. These details are stored on each order item and shown to the administrator.

**22. MySQL persistence and transaction safety**
I asked AI to audit which actions were persisted in MySQL. This confirmed that product/customer changes, orders, stock changes, order statuses, customizations, and reviews use the FastAPI/SQLAlchemy layer. AI also suggested connection health settings and rollback handling when an order or review commit fails.

**23. Completing the former CLI reports in the UI**
I asked AI to check for CLI features that were not visible in the web interface. This led to inventory value, category counts, low/out-of-stock filters, and price-range filters in the admin/customer interfaces, with reusable product report endpoints in the backend.

**24. Customer identity convenience**
I asked AI how customers could place orders and submit reviews without repeatedly remembering their generated ID. The browser remembers the convenience ID locally and auto-fills it, while the authoritative customer, order, and review records remain in MySQL.

## What I did not do

I did not add AI suggestions blindly. I reviewed the implementation, checked the surrounding code, ran syntax/diagnostic validation, and can explain the purpose and logic of the application and its main workflows.