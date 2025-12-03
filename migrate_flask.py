from app import app, db
from sqlalchemy import text

with app.app_context():
    try:
        print("Attempting to add column monto_anticipo...")
        with db.engine.connect() as conn:
            conn.execute(text("ALTER TABLE Reservas ADD COLUMN monto_anticipo DECIMAL(10,2) DEFAULT 0.00;"))
            conn.commit()
        print("Success!")
    except Exception as e:
        print(f"Error: {e}")
