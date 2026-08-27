from models.database import engine
from sqlalchemy import text

with engine.connect() as conn:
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
