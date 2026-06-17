import sqlite3
from datetime import date, datetime, time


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

def get_tasks_by_plan_id(plan_id: int):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                            SELECT t.*
                            FROM tasks t
                            JOIN plan_tasks pt ON pt.task_id = t.id
                            WHERE pt.plan_id = ?
                            ORDER BY t.id ASC
                           ''', (plan_id,))
            results = cursor.fetchall()
            cursor.close()
            return results
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def get_tasks_by_schedule_id(schedule_id: int):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                            SELECT t.*
                            FROM tasks t
                            JOIN schedule_days_task_templates st ON st.task_template_id = t.task_template_id
                            JOIN schedule_days sd ON st.schedule_day_id = sd.id
                            WHERE sd.schedule_id = ?
                            ORDER BY t.id ASC
                           ''', (schedule_id,))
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
                            t.earliest_start_date, t.earliest_start_time, t.deadline_date, t.deadline_time,
                            t.physical_energy_cost, t.initial_mental_energy_cost, duration, t.initial_urgency,
                            t.urgency_function, t.importance_function, o.importance + t.importance as importance,
                            t.started_on
                            FROM tasks t
                            LEFT JOIN objectives o on o.id = t.objective_id
                            WHERE (t.scheduled_date = strftime('%d/%m/%Y',date('now', 'localtime'))
                                    OR t.scheduled_date is NULL)
                                AND t.completed_on is null
                           ''')
            results = cursor.fetchall()
            cursor.close()
            return results
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def select_uncompleted_tasks_with_importance() -> list[sqlite3.Row]:
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                            SELECT t.id, t.name, t.scheduled_date, t.scheduled_time, 
                            t.earliest_start_date, t.earliest_start_time, t.deadline_date, t.deadline_time,
                            t.physical_energy_cost, t.initial_mental_energy_cost, duration, t.initial_urgency,
                            t.urgency_function, t.importance_function, o.importance + t.importance as importance,
                            t.started_on
                            FROM tasks t
                            LEFT JOIN objectives o on o.id = t.objective_id
                            WHERE t.completed_on is null
                           ''')
            results = cursor.fetchall()
            cursor.close()
            return results
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")


def get_tasks_completed_today():
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                            SELECT * FROM tasks 
                            WHERE completed_on >= date('now', 'start of day') 
                              AND completed_on < date('now', 'start of day', '+1 day')
                            ''')
            results = cursor.fetchall()
            cursor.close()
            return results
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def get_tasks_started_today():
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                            SELECT * FROM tasks 
                            WHERE started_on >= date('now', 'start of day') 
                              AND started_on < date('now', 'start of day', '+1 day')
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
            scheduled_time = task['scheduled_time'].strftime("%H:%M:%S") if task['scheduled_time'] is not None and isinstance(task['scheduled_time'], time) else task["scheduled_time"]
            # TODO: Check logic
            deadline_date = task.get('deadline_date', task.get('scheduled_date'))
            deadline_time = task.get('deadline_time', scheduled_time)
            earliest_start_date = task.get('earliest_start_date')
            earliest_start_time = task.get('earliest_start_time')
            cursor.execute('''
                INSERT INTO tasks (name, created_date, scheduled_date, scheduled_time, earliest_start_date, earliest_start_time, deadline_date, deadline_time, physical_energy_cost, initial_mental_energy_cost, duration, initial_urgency, urgency_function, importance, importance_function, objective_id)
                VALUES (?, datetime('now', 'localtime'), ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (task['name'], task['scheduled_date'], scheduled_time, earliest_start_date, earliest_start_time, deadline_date, deadline_time, task['physical_energy_cost'], task['initial_mental_energy_cost'], task['duration'], task['initial_urgency'], task['urgency_function'], task['importance'], task['importance_function'], task['objective_id']))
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

def select_task_by_name_for_today_or_not_scheduled(name):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM tasks t WHERE t.name = ? 
                   --AND completed = 0
                AND (t.scheduled_date = strftime('%d/%m/%Y',date('now', 'localtime'))
                        OR t.scheduled_date is NULL)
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
            time = task['scheduled_time'].strftime("%H:%M:%S") if task['scheduled_time'] is not None and isinstance(task['scheduled_time'], time) else task["scheduled_time"]
            #TODO: Check logic
            deadline_date = task.get('deadline_date', task.get('scheduled_date'))
            deadline_time = task.get('deadline_time', time)
            earliest_start_date = task.get('earliest_start_date')
            earliest_start_time = task.get('earliest_start_time')
            cursor.execute('''
                UPDATE tasks 
                SET name = ?, scheduled_date = ?, scheduled_time = ?, earliest_start_date = ?, earliest_start_time = ?, deadline_date = ?, deadline_time = ?, physical_energy_cost = ?, initial_mental_energy_cost = ?, duration = ?, initial_urgency = ?, urgency_function = ?, importance = ?, importance_function = ?, objective_id = ?  
                WHERE id = ?
            ''', (task['name'], task['scheduled_date'], time, earliest_start_date, earliest_start_time, deadline_date, deadline_time, task['physical_energy_cost'], task['initial_mental_energy_cost'], task['duration'], task['initial_urgency'], task['urgency_function'], task['importance'], task['importance_function'], task['objective_id'], task['id']))
            conn.commit()
            cursor.close()
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def mark_task_as_started(task_id, timestamp=None):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE tasks 
                SET started_on = ?
                WHERE id = ?
            ''', (timestamp or datetime.now().strftime('%Y-%m-%d %H:%M:%S'), task_id))
            conn.commit()
            cursor.close()
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def mark_task_as_completed(task_id, timestamp=None):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE tasks 
                SET completed_on = ?
                WHERE id = ?
            ''', (timestamp or datetime.now().strftime('%Y-%m-%d %H:%M:%S'), task_id))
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
#               PLANS
#-----------------------------------------------------------------------------------------------------------------------------------

def select_all_plans():
    try:
        with sqlite3.connect('todolist.db',
                            # detect_types=sqlite3.PARSE_DECLTYPES
                             ) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM plans')
            results = cursor.fetchall()
            cursor.close()
            return results
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def get_current_plan_for_today():
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                            SELECT *
                            FROM plans
                            WHERE date(created_on) = date('now', 'localtime')
                            ORDER BY datetime(created_on) DESC, id DESC
                            LIMIT 1
                           ''')
            result = cursor.fetchone()
            cursor.close()
            return result
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")


def persist_daily_plan(task_ids: list[int]):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('''
                            SELECT id
                            FROM plans
                            WHERE date(created_on) = date('now', 'localtime')
                              AND original_plan_id is NULL
                            ORDER BY datetime(created_on) ASC, id ASC
                            LIMIT 1
                           ''')
            original_plan = cursor.fetchone()
            original_plan_id = original_plan['id'] if original_plan is not None else None

            cursor.execute('''
                            INSERT INTO plans (created_on, updated_on, original_plan_id)
                            VALUES (datetime('now', 'localtime'), datetime('now', 'localtime'), ?)
                           ''', (original_plan_id,))
            plan_id = cursor.lastrowid

            if task_ids:
                cursor.executemany('''
                                   INSERT INTO plan_tasks (plan_id, task_id)
                                   VALUES (?, ?)
                                   ''', [(plan_id, task_id) for task_id in task_ids])

            conn.commit()
            cursor.close()
            return plan_id
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")
        return None

def get_plan_tasks(plan_id: int):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                            SELECT pt.id, pt.plan_id, pt.task_id, t.name
                            FROM plan_tasks pt
                            JOIN tasks t ON t.id = pt.task_id
                            WHERE pt.plan_id = ?
                            ORDER BY pt.id ASC
                           ''', (plan_id,))
            results = cursor.fetchall()
            cursor.close()
            return results
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")



#-----------------------------------------------------------------------------------------------------------------------------------
#               TASK TEMPLATES
#-----------------------------------------------------------------------------------------------------------------------------------

def select_all_task_templates():
    try:
        with sqlite3.connect('todolist.db',
                            # detect_types=sqlite3.PARSE_DECLTYPES
                             ) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM task_templates')
            results = cursor.fetchall()
            cursor.close()
            return results
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")


def generate_task_based_on_template(template_id):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO tasks (name, created_date, scheduled_time, deadline_date, deadline_time, physical_energy_cost, initial_mental_energy_cost, duration, initial_urgency, urgency_function, importance, importance_function, objective_id, task_template_id)
                SELECT name, datetime('now', 'localtime'), scheduled_time, deadline_date, deadline_time, physical_energy_cost, initial_mental_energy_cost, duration, initial_urgency, urgency_function, importance, mental_energy_cost_function, objective_id, id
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
            scheduled_time = template['scheduled_time'].strftime("%H:%M:%S") if template['scheduled_time'] is not None and isinstance(template['scheduled_time'], time) else template["scheduled_time"]
            #TODO: Check logic
            deadline_date = template.get('deadline_date')
            deadline_time = template.get('deadline_time', scheduled_time)
            cursor.execute('''
                INSERT INTO task_templates (name, scheduled_time, deadline_date, deadline_time, physical_energy_cost, initial_mental_energy_cost, duration, initial_urgency, urgency_function, importance, mental_energy_cost_function, objective_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (template['name'], scheduled_time, deadline_date, deadline_time, template['physical_energy_cost'], template['initial_mental_energy_cost'], template['duration'], template['initial_urgency'], template['urgency_function'], template['importance'], template['importance_function'], template['objective_id']))
            conn.commit()
            cursor.close()
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def update_task_template(template):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            cursor = conn.cursor()
            scheduled_time = template['scheduled_time'].strftime("%H:%M:%S") if template['scheduled_time'] is not None and isinstance(template['scheduled_time'], time) else template["scheduled_time"]
            #TODO: Check logic
            deadline_date = template.get('deadline_date')
            deadline_time = template.get('deadline_time', scheduled_time)
            cursor.execute('''
                UPDATE task_templates 
                SET name = ?, scheduled_time = ?, deadline_date = ?, deadline_time = ?, physical_energy_cost = ?, initial_mental_energy_cost = ?, duration = ?, initial_urgency = ?, urgency_function = ?, importance = ?, mental_energy_cost_function = ?, objective_id = ?
                WHERE id = ?
            ''', (template['name'], scheduled_time, deadline_date, deadline_time, template['physical_energy_cost'], template['initial_mental_energy_cost'], template['duration'], template['initial_urgency'], template['urgency_function'], template['importance'], template['importance_function'], template['objective_id'], template['id']))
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
                else:
                    return None
        except sqlite3.OperationalError as e:
            print(f"An error occurred: {e}")
    return objective_id_cache.get(name, None)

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
                else:
                    return None
        except sqlite3.OperationalError as e:
            print(f"An error occurred: {e}")
    for name, id in objective_id_cache.items():
        if id == objective_id:
            return name
    return None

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
            return result["id"] if result else None
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

#-----------------------------------------------------------------------------------------------------------------------------------
#               SCHEDULES
#-----------------------------------------------------------------------------------------------------------------------------------

def list_schedules():
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM schedules')
            results = cursor.fetchall()
            cursor.close()
            return results
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")

def apply_schedule(schedule_id: int, day_modifier: int = 0):
    try:
        with sqlite3.connect('todolist.db', detect_types=sqlite3.PARSE_DECLTYPES) as conn:
            #TODO: Replicate schedule date logic to deadline and earliest start date
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO tasks (name, created_date, scheduled_date, scheduled_time, deadline_date, deadline_time, physical_energy_cost, initial_mental_energy_cost, duration, initial_urgency, urgency_function, importance, importance_function, objective_id)
                SELECT t.name, date('now'), 
                       iif(sd.day IS NOT NULL, strftime('%d/%m/%Y', date('now', '+' || sd.day || ' days', ? || ' day')), NULL),
                       t.scheduled_time, 
                       iif(sd.day IS NOT NULL, strftime('%d/%m/%Y', date('now', '+' || sd.day || ' days', ? || ' day')), NULL),
                        t.deadline_time, t.physical_energy_cost, t.initial_mental_energy_cost, t.duration, t.initial_urgency, t.urgency_function, t.importance, t.mental_energy_cost_function, t.objective_id
                FROM schedule_days_task_templates st
                JOIN task_templates t ON st.task_template_id = t.id
                JOIN schedule_days sd ON st.schedule_day_id = sd.id
                WHERE sd.schedule_id = ?
            ''', (str(day_modifier), str(day_modifier), schedule_id))
            conn.commit()
            cursor.close()
            return True
    except sqlite3.OperationalError as e:
        print(f"An error occurred: {e}")
        return False

if __name__ == "__main__":
    select_all_tasks()