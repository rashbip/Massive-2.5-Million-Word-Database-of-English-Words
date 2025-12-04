import sqlite3
import chardet

# Detect encoding of words.txt
with open('words.txt', 'rb') as f:
    raw_data = f.read()
    result = chardet.detect(raw_data)
    encoding = result['encoding']

print(f"Detected file encoding: {encoding}")

# Connect to database
conn = sqlite3.connect('merged_dict.sqlite')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS dictionary_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT UNIQUE COLLATE BINARY
)
''')

# Read words with detected encoding
words = raw_data.decode(encoding).splitlines()

inserted_count = 0
for word in words:
    word = word.strip()
    if word:
        try:
            cursor.execute('INSERT INTO dictionary_entries (word) VALUES (?)', (word,))
            inserted_count += 1
        except sqlite3.IntegrityError:
            continue

conn.commit()
conn.close()
print(f"{inserted_count} new words inserted into the database!")
