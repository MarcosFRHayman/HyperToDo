import sqlite3
from datetime import date


#-----------------------------------------------------------------------------------------------------------------------------------
#               TASKS
#-----------------------------------------------------------------------------------------------------------------------------------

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

def select_tasks_for_today_or_not_scheduled_with_importance() -> list[sqlite3.Row]:
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                            SELECT t.id, t.name, t.scheduled_date, t.scheduled_time, 
                            t.physical_energy_cost, t.initial_mental_energy_cost, duration, t.initial_urgency,
                            t.urgency_function, t.importance_function, o.importance + t.importance as importance
                            FROM tasks t
                            LEFT JOIN objectives o on o.id = t.objective_id
                            WHERE (t.scheduled_date = strftime('%d/%m/%Y',date('now'))
                                    OR t.scheduled_date is NULL)
                                AND t.completed_on is null
                           ''')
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
                INSERT INTO tasks (name, created_date, scheduled_date, scheduled_time, physical_energy_cost, initial_mental_energy_cost, duration, initial_urgency, urgency_function, importance, importance_function, objective_id)
                VALUES (?, date('now'), ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (task['name'], task['scheduled_date'], task['scheduled_time'], task['physical_energy_cost'], task['initial_mental_energy_cost'], task['duration'], task['initial_urgency'], task['urgency_function'], task['importance'], task['importance_function'], task['objective_id']))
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

def mark_task_as_started(task_id):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE tasks 
                SET started_on = date('now')
                WHERE id = ?
            ''', (task_id,))
            conn.commit()
            cursor.close()
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def mark_task_as_completed(task_id):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE tasks 
                SET completed_on = date('now')
                WHERE id = ?
            ''', (task_id,))
            conn.commit()
            cursor.close()
            return True
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")
        return False

def delete_task_by_name(name):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM tasks 
                WHERE name = ?
            ''', (name,))
            conn.commit()
            cursor.close()
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

#-----------------------------------------------------------------------------------------------------------------------------------
#               TASK TEMPLATES
#-----------------------------------------------------------------------------------------------------------------------------------


def generate_task_based_on_template(template_id):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO tasks (name, created_date, scheduled_time, physical_energy_cost, initial_mental_energy_cost, duration, initial_urgency, urgency_function, importance, importance_function, objective_id)
                SELECT name, date('now'), scheduled_time, physical_energy_cost, initial_mental_energy_cost, duration, initial_urgency, urgency_function, importance, mental_energy_cost_function, objective_id
                FROM task_templates
                WHERE id = ?
            ''', (template_id,))
            conn.commit()
            cursor.close()
            return True
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")
        return False

def get_task_template_by_name(name: str):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM task_templates WHERE lower(name) = ? 
                """, (name.strip().lower(),))
            result = cursor.fetchone()
            cursor.close()
            return result
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def insert_task_template(template):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO task_templates (name, scheduled_time, physical_energy_cost, initial_mental_energy_cost, duration, initial_urgency, urgency_function, importance, mental_energy_cost_function, objective_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (template['name'], template['scheduled_time'], template['physical_energy_cost'], template['initial_mental_energy_cost'], template['duration'], template['initial_urgency'], template['urgency_function'], template['importance'], template['importance_function'], template['objective_id']))
            conn.commit()
            cursor.close()
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def update_task_template(template):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE task_templates 
                SET name = ?, scheduled_time = ?, physical_energy_cost = ?, initial_mental_energy_cost = ?, duration = ?, initial_urgency = ?, urgency_function = ?, importance = ?, mental_energy_cost_function = ?, objective_id = ?
                WHERE id = ?
            ''', (template['name'], template['scheduled_time'], template['physical_energy_cost'], template['initial_mental_energy_cost'], template['duration'], template['initial_urgency'], template['urgency_function'], template['importance'], template['importance_function'], template['objective_id'], template['id']))
            conn.commit()
            cursor.close()
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def delete_task_template_by_name(name) -> bool:
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM task_templates
                WHERE name = ?
            ''', (name,))
            conn.commit()
            cursor.close()
            return True
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")
        return False



#-----------------------------------------------------------------------------------------------------------------------------------
#               OBJECTIVES
#-----------------------------------------------------------------------------------------------------------------------------------

objective_id_cache = {}

def get_objective_id_by_name(name: str):
    if name not in objective_id_cache:
        try:
            with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT id, name FROM objectives
                    """)
                result = cursor.fetchall()
                cursor.close()
                if result:
                    for row in result:
                        objective_id_cache[row['name']] = row['id']
                    return objective_id_cache.get(name, None)
                else:
                    return None
        except sqlite3.OperationalError as e:
            print(f"An error occurred: {e}")

def get_objective_name_by_id(objective_id: int):
    if objective_id not in objective_id_cache.values():
        try:
            with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT id, name FROM objectives
                    """)
                result = cursor.fetchall()
                cursor.close()
                if result:
                    for row in result:
                        objective_id_cache[row['name']] = row['id']
                    for name, id in objective_id_cache.items():
                        if id == objective_id:
                            return name
                    return None
                else:
                    return None
        except sqlite3.OperationalError as e:
            print(f"An error occurred: {e}")

#-----------------------------------------------------------------------------------------------------------------------------------
#               FUNCTIONS
#-----------------------------------------------------------------------------------------------------------------------------------

def get_function_by_id(function_id: int):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM functions WHERE id = ?
                """, (function_id,))
            result = cursor.fetchone()
            cursor.close()
            return result
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def get_function_by_name(name: str):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM functions WHERE lower(name) = ? 
                """, (name.strip().lower(),))
            result = cursor.fetchone()
            cursor.close()
            return result
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")



if __name__ == "__main__":
    select_all_tasks()