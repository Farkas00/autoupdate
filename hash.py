import bcrypt
import sqlite3

def hash_password(password: str) -> str:
    # returns a string for storing in SQLite TEXT column
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    
def check_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


# Example usage
admin_password = hash_password("admin")
dentist3_password = hash_password("dentist3")
dentist4_password = hash_password("dentist4")



users = [
    (5, 'admin1', admin_password, 'admin', 'Cristiano Ronaldo'),
    (6, 'dentist3', dentist3_password, 'dentist', 'Lionel Pepsi'),
    (7, 'dentist4', dentist4_password, 'dentist', 'Mike Hawk'),
            ]
conn = sqlite3.connect('dental_clinic.db')
cursor = conn.cursor()
for user in users:
    cursor.execute("""
    INSERT OR IGNORE INTO users (user_id, username, password_hash, role, full_name)
    VALUES (?, ?, ?, ?, ?)
    """, user)

conn.commit()
conn.close()


