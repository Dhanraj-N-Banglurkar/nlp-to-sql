import sqlite3
import os

# Create the database file
db_path = os.path.join(os.path.dirname(__file__), '..', 'cities.db')

# Connect to SQLite database (creates file if it doesn't exist)
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create cities table
cursor.execute('''
CREATE TABLE IF NOT EXISTS cities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    country TEXT NOT NULL,
    population INTEGER NOT NULL,
    area REAL NOT NULL,
    density REAL,
    continent TEXT,
    founded_year INTEGER
)
''')

# Sample data - 15 diverse cities
cities_data = [
    ('Tokyo', 'Japan', 37400000, 2191.0, 17066.0, 'Asia', 1457),
    ('Delhi', 'India', 31400000, 1484.0, 21163.0, 'Asia', 1450),
    ('Shanghai', 'China', 27800000, 6341.0, 4383.0, 'Asia', 1291),
    ('São Paulo', 'Brazil', 22400000, 1521.0, 14723.0, 'South America', 1554),
    ('Mumbai', 'India', 20700000, 603.0, 34333.0, 'Asia', 1507),
    ('Beijing', 'China', 20500000, 16411.0, 1250.0, 'Asia', 1045),
    ('Cairo', 'Egypt', 20900000, 3085.0, 6775.0, 'Africa', -969),
    ('Dhaka', 'Bangladesh', 21700000, 306.0, 70900.0, 'Asia', 1608),
    ('Mexico City', 'Mexico', 21800000, 1485.0, 14677.0, 'North America', 1325),
    ('New York', 'United States', 18800000, 8683.0, 2165.0, 'North America', 1624),
    ('London', 'United Kingdom', 9540000, 1572.0, 6069.0, 'Europe', 43),
    ('Paris', 'France', 11020000, 2845.0, 3873.0, 'Europe', -250),
    ('Sydney', 'Australia', 5300000, 12368.0, 428.0, 'Oceania', 1788),
    ('Los Angeles', 'United States', 12500000, 12562.0, 995.0, 'North America', 1781),
    ('Singapore', 'Singapore', 5900000, 728.0, 8103.0, 'Asia', 1819)
]

# Insert sample data
cursor.executemany('''
INSERT INTO cities (name, country, population, area, density, continent, founded_year)
VALUES (?, ?, ?, ?, ?, ?, ?)
''', cities_data)

conn.commit()
conn.close()

print(f"✅ Database created successfully at: {db_path}")
print(f"✅ Inserted {len(cities_data)} cities into the database")
