import sqlite3
conn = sqlite3.connect("RENT_bills.db")
cursor = conn.cursor()
cursor.execute("""create table if not exists bills(id integer primary key autoincrement, rent REAL,food REAL, 
       electricity_units REAL,charge_per_units REAL, person integer,total_bill REAL,per_person REAL,created_at DATETIME DEFALUT CURRENT_TIMESTAMP) """)
conn.commit()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
print(cursor.fetchall())
conn.close()
print ("database is connected")

