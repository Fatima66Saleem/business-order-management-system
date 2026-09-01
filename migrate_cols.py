from models.database import engine
from sqlalchemy import text

with engine.connect() as conn:
    # Add the product gallery table for existing databases
    try:
        conn.execute(text("CREATE TABLE IF NOT EXISTS product_images (id INT AUTO_INCREMENT PRIMARY KEY, product_id VARCHAR(20) NOT NULL, image_url VARCHAR(255) NOT NULL, sort_order INT NOT NULL DEFAULT 0, CONSTRAINT fk_product_images_product FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE)"))
        print("Ensured product_images table")
    except Exception as e:
        print("product_images:", str(e)[:100])

    # Add product image path for existing databases
    try:
        conn.execute(text("ALTER TABLE products ADD COLUMN image_url VARCHAR(255) NULL"))
        print("Added product image column")
    except Exception as e:
        print("image_url:", str(e)[:100])

    # Add status column
    try:
        conn.execute(text("ALTER TABLE orders ADD COLUMN status VARCHAR(20) DEFAULT 'Pending'"))
        print("Added status column")
    except Exception as e:
        print("status:", str(e)[:100])

    # Update existing rows to have Pending status
    try:
        conn.execute(text("UPDATE orders SET status = 'Pending' WHERE status IS NULL"))
        print("Updated existing rows")
    except Exception as e:
        print("update:", str(e)[:100])

    # Add source column (web = customer checkout, manual = admin phone/WhatsApp order)
    try:
        conn.execute(text("ALTER TABLE orders ADD COLUMN source VARCHAR(20) DEFAULT 'web'"))
        print("Added source column")
    except Exception as e:
        print("source:", str(e)[:100])

    # Existing orders were placed before this feature existed, so treat them as web orders
    try:
        conn.execute(text("UPDATE orders SET source = 'web' WHERE source IS NULL"))
        print("Backfilled source for existing rows")
    except Exception as e:
        print("backfill source:", str(e)[:100])

    # Add delivery fee for orders created with city-based delivery pricing.
    try:
        conn.execute(text("ALTER TABLE orders ADD COLUMN delivery_fee FLOAT NOT NULL DEFAULT 0"))
        print("Added delivery fee column")
    except Exception as e:
        print("delivery_fee:", str(e)[:100])

    try:
        conn.execute(text("ALTER TABLE orders ADD COLUMN admin_note TEXT NULL"))
        print("Added order review note column")
    except Exception as e:
        print("admin_note:", str(e)[:100])

    try:
        conn.execute(text("ALTER TABLE orders ADD COLUMN customer_reply TEXT NULL"))
        print("Added customer reply column")
    except Exception as e:
        print("customer_reply:", str(e)[:100])

    # Add password_hash column for customers who sign up with a password
    try:
        conn.execute(text("ALTER TABLE customers ADD COLUMN password_hash VARCHAR(255) NULL"))
        print("Added password_hash column")
    except Exception as e:
        print("password_hash:", str(e)[:100])

    try:
        conn.execute(text("ALTER TABLE customers ADD COLUMN email_verified TINYINT NOT NULL DEFAULT 0"))
        print("Added email verification column")
    except Exception as e:
        print("email_verified:", str(e)[:100])

    try:
        conn.execute(text("ALTER TABLE customers ADD COLUMN delivery_address VARCHAR(500) NULL"))
        print("Added delivery address column")
    except Exception as e:
        print("delivery_address:", str(e)[:100])

    try:
        conn.execute(text("CREATE TABLE IF NOT EXISTS email_verification_codes (id INT AUTO_INCREMENT PRIMARY KEY, email VARCHAR(100) NOT NULL, purpose VARCHAR(20) NOT NULL, code_hash VARCHAR(128) NOT NULL, payload TEXT NULL, expires_at DATETIME NOT NULL, INDEX ix_email_verification_codes_email_purpose (email, purpose))"))
        print("Ensured email verification codes table")
    except Exception as e:
        print("email verification codes:", str(e)[:100])

    conn.commit()
    print("Migration complete!")
