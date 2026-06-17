import repository
import planner
from date_util import parse_date, parse_time
from datetime import datetime
from util import sqliteRow_to_dict

def save_task(task_data, is_update=False):
    """Parses relations and saves/updates a task."""
    _resolve_relations(task_data)
    
    # Parse dates if they are provided as strings
    if 'scheduled_date' in task_data and isinstance(task_data['scheduled_date'], str):
        task_data['scheduled_date'] = parse_date(task_data['scheduled_date'] or "hoje")
    if 'scheduled_time' in task_data and isinstance(task_data['scheduled_time'], str):
        task_data['scheduled_time'] = parse_time(task_data['scheduled_time'] or "23:59")

    if is_update:
        return repository.update_task(task_data)
    else:
        return repository.insert_task(task_data)

def save_template(template_data, is_update=False):
    """Parses relations and saves/updates a task template."""
    _resolve_relations(template_data)
    
    if 'scheduled_time' in template_data and isinstance(template_data['scheduled_time'], str):
        template_data['scheduled_time'] = parse_time(template_data['scheduled_time'] or "23:59")

    if is_update:
        return repository.update_task_template(template_data)
    else:
        return repository.insert_task_template(template_data)

def _resolve_relations(data):
    """Helper to convert string names to database IDs/Functions."""
    urg_func_str = data.get('urgency_function')
    imp_func_str = data.get('importance_function')
    obj_name = data.get('objective_id')

    if isinstance(urg_func_str, str) and urg_func_str.strip(): 
        data['urgency_function'] = repository.get_function_by_name(urg_func_str)
    if isinstance(imp_func_str, str) and imp_func_str.strip(): 
        data['importance_function'] = repository.get_function_by_name(imp_func_str)
    if isinstance(obj_name, str) and obj_name.strip(): 
        data['objective_id'] = repository.get_objective_id_by_name(obj_name)

def generate_daily_plan():
    """Fetches tasks, constraints, and returns optimized plan."""
    tasks = repository.select_tasks_for_today_or_not_scheduled_with_importance()
    available_time = planner.get_time_constraint()
    available_mental_energy, available_physical_energy = planner.get_mental_and_physical_budget()
    
    optimized_tasks, discarded_tasks = planner.get_tasks_to_do(
        tasks, available_mental_energy, available_physical_energy, available_time
    )
    return optimized_tasks, discarded_tasks

def generate_weekly_plan():
    """Fetches tasks, constraints, and returns optimized plan."""
    tasks_rows = repository.select_uncompleted_tasks_with_importance()
    #available_time = planner.get_time_constraint()
    #available_mental_energy, available_physical_energy = planner.get_mental_and_physical_budget()
    tasks = [sqliteRow_to_dict(row) for row in tasks_rows]
    
    weekly_tasks = planner.get_weekly_tasks_to_do(tasks)
    return weekly_tasks

def persist_plan(task_ids):
    """Saves the generated plan to the database."""
    return repository.persist_daily_plan(task_ids)

def apply_schedule(schedule_id, days_modifier=0):
    """Applies a routine to the schedule."""
    return repository.apply_schedule(schedule_id, day_modifier=days_modifier)

def mark_task_as_completed_by_name(name, time_str=None):
    """Marks a task completed, generating the timestamp if needed."""
    task = repository.select_task_by_name_for_today_or_not_scheduled(name)
    if not task:
        return False, "Task not found"
        
    completed_time = parse_time(time_str) if time_str else datetime.now().time()
    timestamp = datetime.combine(datetime.now().date(), completed_time).strftime('%Y-%m-%d %H:%M:%S')
    success = repository.mark_task_as_completed(task['id'], timestamp)
    return success, timestamp

# --- New Viewing Functionality ---
def get_tasks_for_plan(plan_id):
    """Assuming repository has a generic way to fetch plan tasks."""
    # Note: Ensure repository.get_tasks_by_plan_id exists in your repository.py
    return repository.get_tasks_by_plan_id(plan_id)

def get_tasks_for_schedule(schedule_id):
    """Assuming repository has a generic way to fetch schedule tasks."""
    # Note: Ensure repository.get_tasks_by_schedule_id exists in your repository.py
    return repository.get_tasks_by_schedule_id(schedule_id)