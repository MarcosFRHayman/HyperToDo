
import sqlite3

def select_all_tasks():
    try:
        with sqlite3.connect('todolist.db',
                            # detect_types=sqlite3.PARSE_DECLTYPES
                             ) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM tasks')
            results = cursor.fetchall()
            cursor.close()
            return results
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def insert_task(task):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            alarm = True if task['alarm'].lower() == 'sim' else False
            cursor.execute('''
                INSERT INTO tasks (name, alarm, scheduled_date, scheduled_time)
                VALUES (?, ?, ?, ?)
            ''', (task['name'], alarm, task['scheduled_date'], task['scheduled_time']))
            conn.commit()
            cursor.close()
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def select_task_by_name(name):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM tasks WHERE name = ? 
                   --AND completed = 0
                ORDER BY scheduled_date DESC, scheduled_time DESC 
                LIMIT 1
                """, (name,))
            result = cursor.fetchone()
            cursor.close()
            return result
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def update_task(task):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            alarm = True if task['alarm'].lower() == 'sim' else False
            cursor.execute('''
                UPDATE tasks 
                SET name = ?, alarm = ?, scheduled_date = ?, scheduled_time = ?
                WHERE id = ?
            ''', (task['name'], alarm, task['scheduled_date'], task['scheduled_time'], task['id']))
            conn.commit()
            cursor.close()
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    select_all_tasks()