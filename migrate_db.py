import pymysql

db_user = 'root'
db_password = 'U!A2025'
db_host = 'localhost'
db_name = 'gestion_hoteles'

try:
    connection = pymysql.connect(host=db_host, user=db_user, password=db_password, database=db_name)
    cursor = connection.cursor()
    
    print("Adding column monto_anticipo to Reservas table...")
    sql = "ALTER TABLE Reservas ADD COLUMN monto_anticipo DECIMAL(10,2) DEFAULT 0.00;"
    cursor.execute(sql)
    connection.commit()
    print("Column added successfully.")
    
except Exception as e:
    print(f"Error: {e}")
finally:
    if 'connection' in locals() and connection.open:
        connection.close()
