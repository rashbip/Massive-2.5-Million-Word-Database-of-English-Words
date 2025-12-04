"""
update_types.py

This script updates the 'type' column in the SQLite dictionary database
(dictionary_entries) for multiple types based on TXT files. 

Features:
- Automatically adds the 'type' column if missing
- Reads words from TXT files (one word per line)
- Case-insensitive matching
- Preserves existing types and appends new ones without duplication
- Batch processing for large files
- Handles numbers, words, hyphens, apostrophes, dots, etc.
"""

import sqlite3
import os

# =============================
# CONFIG: Map type names to files
# =============================
type_files = {
    'adjective': 'adj.txt',
    'noun': 'nouns.txt',
    'verb': 'verb.txt',
    'conjunction': 'conjunction.txt',
    'pronoun': 'pronoun.txt',
    'number': 'number.txt',
    'determiner': 'determiner.txt',
    'adposition': 'adposition.txt',
    'particle': 'particle.txt'
}

# =============================
# DATABASE CONNECTION
# =============================
db_file = 'merged_dict.sqlite'
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# =============================
# Ensure 'type' column exists
# =============================
cursor.execute("PRAGMA table_info(dictionary_entries)")
columns = [col[1] for col in cursor.fetchall()]
if 'type' not in columns:
    cursor.execute("ALTER TABLE dictionary_entries ADD COLUMN type TEXT")
    print("Column 'type' added to the table.")

# =============================
# FUNCTION TO PROCESS ONE TYPE
# =============================
def update_type(type_name, filename):
    """
    Updates words in the database for a given type.

    Args:
        type_name (str): The type to assign (e.g., 'noun', 'verb').
        filename (str): Path to the TXT file containing words.
    
    Returns:
        int: Number of words updated
    """
    if not os.path.exists(filename):
        print(f"File '{filename}' not found! Skipping {type_name}.")
        return 0

    # Read words from file
    words = []
    with open(filename, 'r', encoding='utf-8') as f:
        for line in f:
            word = line.strip()
            if word:  # ignore empty lines
                words.append(word.lower())  # case-insensitive matching

    if not words:
        print(f"No valid words found in {filename}. Skipping {type_name}.")
        return 0

    updated_count = 0
    batch_size = 5000  # batch processing for speed

    for i in range(0, len(words), batch_size):
        batch = words[i:i+batch_size]
        placeholders = ",".join(["?"] * len(batch))

        # 1️⃣ Append type if word already has another type and doesn't already include this type
        cursor.execute(f"""
            UPDATE dictionary_entries
            SET type = type || ' , {type_name}'
            WHERE LOWER(word) IN ({placeholders}) AND type IS NOT NULL AND type != '' AND type NOT LIKE ?
        """, batch + [f"%{type_name}%"])
        updated_count += cursor.rowcount

        # 2️⃣ Set type if word has no type yet
        cursor.execute(f"""
            UPDATE dictionary_entries
            SET type = ?
            WHERE LOWER(word) IN ({placeholders}) AND (type IS NULL OR type = '')
        """, [type_name] + batch)
        updated_count += cursor.rowcount

        # Live progress
        print(f"Processed {min(i+batch_size, len(words))}/{len(words)} words for type '{type_name}'...", end='\r')

    print(f"\nFinished type '{type_name}'. Total words updated: {updated_count}")
    return updated_count

# =============================
# PROCESS ALL TYPES
# =============================
total_updated = 0
for t, f in type_files.items():
    total_updated += update_type(t, f)

# Commit and close
conn.commit()
conn.close()
print(f"\nAll types processed. Total words updated: {total_updated}")
