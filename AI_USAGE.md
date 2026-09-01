# AI Usage Documentation

This document explains where and how I used AI assistance (including Claude and GitHub Copilot) during the development of this project, as required by the assignment.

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

**25. Product images in customer and admin order views**
I identified that product images were available in the catalogue but not preserved in the customer cart or visible with admin order line items. AI helped trace the product-image and order-response data flow. I added the product image URL to the order response and used each cart item's product image in the customer interface, with a fallback placeholder when an image file is missing.

**26. Improving the customization transition**
I reported that the product-detail modal remained open behind the customization form. AI helped identify the modal control functions and I changed the flow so selecting “Customize & Add to Cart” closes the detail modal before opening the customization form.

**27. Delivery cities and charges**
I asked how to verify delivery locations and include delivery charges in the final order total. AI helped design a server-side delivery helper that checks a city through Open-Meteo with a Pakistan-only filter. I added persistent `delivery_fee` storage to orders, database migration support, checkout/tracking/admin total breakdowns, and a fallback rate for any other verified Pakistan city. I also tested that Pakpattan is accepted and that a non-Pakistan city is rejected.

**28. Protecting detailed order tracking**
After expanding the tracking result to show customer contact and delivery details, AI highlighted that public order-ID lookup would expose private data. I changed the order endpoint so a customer can view only their own order and an administrator can view any order; the customer page now sends the logged-in token when tracking.

**29. Manual WhatsApp orders for new customers**
I pointed out that the manual order screen only allowed selection of existing customers. AI helped add an “Add new customer” option that shows inline name, phone/WhatsApp, optional email, and Pakistan city fields. The admin flow creates and validates the customer first, then creates the order with the same server-side delivery calculation.

**30. Groq AI assistant model configuration**
When the website chat returned a Groq `model_not_found` error, AI helped locate the configured model in `services/groq_agent.py`. I updated the default to `openai/gpt-oss-20b`, documented the `GROQ_MODEL` override, restarted the server, and tested product search through the chat widget.

**31. Custom material availability review workflow**
I raised the practical issue that a customer can request a custom colour or material that may not be available. AI helped turn this into an order workflow: customized orders begin in `Pending Review`, the admin can save a material-review note and choose `Processing`, `Needs Customer Reply`, or `Cancelled`, and the customer can see the update in order tracking. The update is also emailed when SMTP is configured. I added stock restoration on cancellation so an unavailable custom order does not permanently reduce product stock.

**32. Email verification with one-time codes**
I asked for the same email-code verification commonly used by shopping websites. AI helped design an SMTP-based six-digit OTP process for customer sign-up and login. I added an email-verification table, hashed code storage, 10-minute expiry, replacement-code invalidation, and customer screens to enter the code. I learned that Gmail requires a Google App Password instead of the normal Gmail password.

**33. Complete delivery address separate from city**
I noticed that a verified city alone is not enough for a courier to deliver an order. AI helped separate the verified delivery city from a complete address containing house/flat number, street, area, and landmark. I added database migration support, customer sign-up fields, admin customer management fields, manual WhatsApp order fields, tracking display, and an API check that blocks an order with an incomplete address.

**34. Improving the About, Contact, and Reviews pages**
I found the informational pages too plain compared with the main shop. AI helped redesign them with image-led hero sections, more deliberate visual hierarchy, useful contact actions, a craft-process section, live review summary placement, and responsive mobile layouts. I kept the existing review API IDs and login/review behavior intact while changing the presentation.

**35. Resolving floating cart and AI chat overlap**
I reported that the customer cart button and AI assistant appeared on top of each other in the bottom-right corner. AI helped trace their fixed-position CSS rules. I moved the cart to a consistent slot above the assistant and hid it while the chat panel is open, then tested the computed browser positions to confirm they do not overlap.

**36. Currency and missing-price behavior in the AI assistant**
I noticed the customer assistant showed a product price with `$` and described a zero-price catalogue item as free. AI helped verify that the database price was actually zero, then I updated the assistant instructions to use Pakistani rupees (`Rs.`), avoid plain-text Markdown markers, and flag a zero price as missing configuration instead of treating the item as free.

**37. Customer profile and password guidance**
I asked for customers to save and reuse their contact and delivery information. AI helped create a customer-owned profile API and a My Profile modal where the signed-in customer can edit their name, phone, delivery city, and complete delivery address. I also added password Show/Hide controls and live strong-password guidance. AI explained that an existing password cannot safely be shown later or sent by email because passwords are stored only as bcrypt hashes; the Show control applies only while the customer is typing it.

**38. Customer approval of a material alternative**
I found that a normal email reply such as “make it red instead” does not automatically change an order because the project does not read incoming Gmail messages. AI helped add a secure alternative in the customer tracking page: when an order is `Needs Customer Reply`, the customer can add their response and select **Approve alternative**. The API verifies that they own the order, stores the response, changes the status to `Processing`, and shows the approval to the admin.

**39. Removing the need to remember order IDs**
I noticed that expecting a customer to remember an order ID makes material-alternative approval difficult. AI helped add an authenticated `My Orders` endpoint and storefront list. A logged-in customer can now select one of their own orders directly, view the existing detailed tracking result, and approve an alternative without typing an order ID. The manual ID field remains available as a fallback.

**40. Simplifying the logged-in customer navigation**
I noticed that My Orders appeared twice after the profile and order-list features were added. AI helped identify the duplicate link in the account area, remove it, and tighten the navigation spacing so My Orders remains one clear action while My Profile and Log out stay grouped with the signed-in customer name.

**41. Verifying fresh database setup**
During the final documentation review, AI and I checked that the documented table list matched `create_tables.py`. We found that the email-verification model was not imported by the table creation script, so a fresh database would miss the OTP table. I added the import and updated the setup comment so a new installation creates all seven required tables.

## What I did not do

I did not add AI suggestions blindly. I reviewed the implementation, checked the surrounding code, ran syntax/diagnostic validation, applied the database migration where required, and can explain the purpose and logic of the application and its main workflows.