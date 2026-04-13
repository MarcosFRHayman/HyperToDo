import sqlite3
import os

def dump_database(db_file, output_sql_file):
    """
    Reads an SQLite database and writes its dump to a .sql file.
    """
    # Check if the database file exists before trying to connect
    if not os.path.exists(db_file):
        print(f"Error: The database file '{db_file}' does not exist.")
        return

    conn = None
    try:
        # 1. Connect to the SQLite database
        conn = sqlite3.connect(db_file)
        
        # 2. Open the destination .sql file in write mode
        # Using utf-8 encoding ensures special characters are saved correctly
        with open(output_sql_file, 'w', encoding='utf-8') as f:
            
            # 3. Use iterdump() to yield SQL commands one by one
            for line in conn.iterdump():
                f.write(f"{line}\n")
                
        print(f"Success! Database '{db_file}' has been dumped to '{output_sql_file}'.")

    except sqlite3.Error as e:
        print(f"SQLite error occurred: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        # 4. Always close the connection when done
        if conn:
            conn.close()

if __name__ == "__main__":
    # --- Configuration ---
    # Replace these variables with your actual file names
    SOURCE_DB = 'backup_todolist.db' 
    OUTPUT_SQL = 'backup_test.sql'
    
    dump_database(SOURCE_DB, OUTPUT_SQL)