# AI Usage Documentation

This document explains where and how I used AI assistance (Claude) during the development of this project, as required by the assignment.

## How I used AI

I used AI mainly as a learning and debugging assistant to understand Python concepts I hadn't fully grasped from my course, and to get guidance on how to structure the application. I wrote and typed all the code myself, tested it, and fixed issues as they came up. When I didn't understand something, I asked for a simpler explanation before moving forward.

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

## What I did not do

I did not copy-paste any code without understanding it. Every function was typed by me, and I can explain the purpose and logic of every part of this application.