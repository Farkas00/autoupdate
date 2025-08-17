import sqlite3

# Create connection to database (creates file if it doesn't exist)
conn = sqlite3.connect('dental_clinic.db')
cursor = conn.cursor()