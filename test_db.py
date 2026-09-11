import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="zcbmqet@787878",
        database="face_recognizer",
    )
    my_cursor = conn.cursor()

    # 1. Let's see if the table layout matches what your code expects
    print("--- Checking Table Structure ---")
    my_cursor.execute("DESCRIBE student")
    columns = my_cursor.fetchall()
    for col in columns:
        print(f"Column Name: {col[0]} | Type: {col[1]}")

    # 2. Let's see what data is actually inside your table right now
    print("\n--- Current Stored Rows ---")
    my_cursor.execute("SELECT * FROM student")
    rows = my_cursor.fetchall()
    if not rows:
        print("The table is completely EMPTY!")
    for row in rows:
        print(row)

    conn.close()

except Exception as e:
    print(f"\n[CRITICAL DATABASE ERROR]: {e}")