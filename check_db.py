#!/usr/bin/env python3

import sqlite3

conn = sqlite3.connect('data/claims_processing.db')
cursor = conn.cursor()

# Check tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print('Tables:', tables)

for table in tables:
    table_name = table[0]
    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
    count = cursor.fetchone()[0]
    print(f'{table_name}: {count} records')
    
    # Show a sample record if exists
    if count > 0:
        cursor.execute(f'SELECT * FROM {table_name} LIMIT 1')
        sample = cursor.fetchone()
        print(f'Sample from {table_name}:', sample)

conn.close()