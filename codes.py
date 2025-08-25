import bcrypt
import sqlite3

def hash_password(password: str) -> str:
    # returns a string for storing in SQLite TEXT column
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    
def check_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


# Example usage
admin_code = hash_password("admin")
tehnician_code = hash_password("andreea")
tehnician_code2 = hash_password("adela")




codes = [
    (1, 'admin', admin_code, "admin"),
    (2, 'tehnician', tehnician_code, 'andreea'),
    (3, 'tehnician', tehnician_code2, 'adela'),
            ]
conn = sqlite3.connect('dental_clinic.db')
cursor = conn.cursor()
for code in codes:
    cursor.execute("""
    INSERT OR IGNORE INTO codes (code_id, role, code, username)
    VALUES (?, ?, ?, ?)
    """, code)

conn.commit()
conn.close()