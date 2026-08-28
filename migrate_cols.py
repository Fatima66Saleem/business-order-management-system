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

    conn.commit()
    print("Migration complete!")
