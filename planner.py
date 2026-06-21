from datetime import datetime, timedelta
from repository import get_function_by_id, get_tasks_completed_today, get_tasks_started_today
from math import log, exp

import mils

urgency_weight = 1.0
importance_weight = 1.0

max_physical_energy = 30
max_mental_energy = 50

START_OF_DAY_HOUR = 7
END_OF_DAY_HOUR = 22


def _task_value(task, key):
    try:
        return task[key]
    except (KeyError, IndexError, TypeError):
        return None


def _parse_task_datetime(task, date_key: str, time_key: str) -> datetime | None:
    date_value = _task_value(task, date_key)
    time_value = _task_value(task, time_key)

    if date_value is None or time_value is None:
        return None

    parsed_date = None
    if isinstance(date_value, datetime):
        parsed_date = date_value.date()
    elif hasattr(date_value, "year") and hasattr(date_value, "month") and hasattr(date_value, "day"):
        parsed_date = date_value
    else:
        date_text = str(date_value).strip()
        for date_format in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                parsed_date = datetime.strptime(date_text, date_format).date()
                break
            except ValueError:
                continue

    parsed_time = None
    if hasattr(time_value, "hour") and hasattr(time_value, "minute"):
        parsed_time = time_value
    else:
        time_text = str(time_value).strip()
        for time_format in ("%H:%M:%S", "%H:%M"):
            try:
                parsed_time = datetime.strptime(time_text, time_format).time()
                break
            except ValueError:
                continue

    if parsed_date is None or parsed_time is None:
        return None

    return datetime.combine(parsed_date, parsed_time)


def calculate_optimal_combination_of_tasks(tasks: list, mental_budget: int, physical_budget: int, time_constraint: int):
    print("Start\n")
    print(f"Mental budget: {mental_budget}, Physical budget: {physical_budget}, Time constraint: {time_constraint}\n")
    task_size = len(tasks)
    best_solution: list[bool] = [False for _ in range(task_size)]
    best_priority = 0
    physical_cost_of_best = 0
    mental_cost_of_best = 0
    time_cost_of_best = 0
    current_solution = [False for _ in range(task_size)]
    while entire_list_binary_true(current_solution) == False:
        priority_value = 0
        current_mental_cost = 0
        current_physical_cost = 0
        time_cost = 0
        current_solution = binary_add_one(current_solution)
        exceeded = False
        for i, parent_task in enumerate(tasks):
            task = parent_task["task"]
            if current_solution[i]:
                priority_value += parent_task["priority"]
                current_mental_cost += task["initial_mental_energy_cost"]
                current_physical_cost += task["physical_energy_cost"]
                # if the task already started today, we reduce the duration from the time difference since the moment it started
                if task["started_on"] is not None:
                    started_on = datetime.strptime(task["started_on"], "%Y-%m-%d %H:%M:%S")
                    time_diff = (datetime.now() - started_on).total_seconds() // 60
                    time_cost -= time_diff
                time_cost += task["duration"]
                if (current_mental_cost > mental_budget) or (current_physical_cost > physical_budget) or (time_cost > time_constraint):
                    exceeded = True
                    break
        #print(f"Current solution: {current_solution}, exceeded: {exceeded}, priority value: {priority_value}, mental cost: {current_mental_cost}, physical cost: {current_physical_cost}, time cost: {time_cost}")
        if not exceeded and priority_value > best_priority:
            best_solution = current_solution.copy()
            best_priority = priority_value
            physical_cost_of_best = current_physical_cost
            mental_cost_of_best = current_mental_cost
            time_cost_of_best = time_cost
    task_solution = []
    discarded_tasks = []
    for i, value in enumerate(best_solution):
        if value:
            task_solution.append(tasks[i])
        else:
            discarded_tasks.append(tasks[i])
    print(f"\nBest solution: {best_solution}, Best priority: {best_priority},\n available time left: {time_constraint - time_cost_of_best}, avail. mental: {mental_budget - mental_cost_of_best}, avail. physical: {physical_budget - physical_cost_of_best}")
    return (sorted(task_solution, key=lambda x: x["priority"], reverse=True), discarded_tasks)

def calculate_current_urgency(task, now: datetime = None) -> float:
    if now is None:
        now = datetime.now()

    earliest_start = _parse_task_datetime(task, "earliest_start_date", "earliest_start_time")
    deadline = _parse_task_datetime(task, "deadline_date", "deadline_time")
    scheduled_time = _parse_task_datetime(task, "scheduled_date", "scheduled_time")

    if earliest_start is None or deadline is None or deadline <= earliest_start:
        anchor_time = deadline or earliest_start or scheduled_time
        return calculate_late_task_urgency(task, now, anchor_time)

    if now <= earliest_start:
        return 0.0

    if now >= deadline:
        return calculate_late_task_urgency(task, now, deadline)

    elapsed_seconds = (now - earliest_start).total_seconds()
    total_seconds = (deadline - earliest_start).total_seconds()
    if total_seconds <= 0:
        return 0.0

    return max(0.0, min(100.0, (elapsed_seconds / total_seconds) * 100.0))


def calculate_late_task_urgency(task, now: datetime, scheduled_time: datetime | None) -> float:
    if scheduled_time is None:
        return task["initial_urgency"]

    urgency_function = get_function_by_id(task["urgency_function"])
    return 100 + calculate_urgency_in_time(now, scheduled_time, task["initial_urgency"], urgency_function)

def calculate_urgency_in_time(now: datetime, scheduled_time: datetime, initial_urgency: float, urgency_function) -> float:
    #TODO: get the time_scale from the function in the database
    time_scale = 0.016
    time_diff = (now - scheduled_time).total_seconds() // 60 # time diff in minutes
    value = initial_urgency
    if (urgency_function is not None):
        value += urgency_function["const"] 
        value += urgency_function["x1"] * (time_diff * time_scale)
        value += urgency_function["x2"] * ((time_diff * time_scale) ** 2) 
        value += urgency_function["x3"] * (time_diff * time_scale ** 3) 
        value += urgency_function["x4"] * (time_diff * time_scale ** 4) 
        value += urgency_function["log"] * log(time_diff * time_scale) if urgency_function["log"] != 0 and time_diff > 0 else 0
        value += urgency_function["exp"] * exp(time_diff * time_scale) if urgency_function["exp"] != 0 else 0

    #print(f"Time diff: {time_diff}, Urgency value: {value}")
    return value

def calculate_current_priority(task, time: datetime = None) -> float:
    if time is None:
        time = datetime.now()
    return task["duration"] * importance_weight * (100 * (task["importance"] / 12)) + urgency_weight * calculate_current_urgency(task, time)

def calculate_weekly_priority(task, time: datetime = None) -> float:
    if time is None:
        time = datetime.now()
    # For weekly priority, we consider urgency as a penalty, because we want "calmer" weeks as solutions
    return task["duration"] * importance_weight * (100 * (task["importance"] / 12)) + urgency_weight * (100 - calculate_current_urgency(task, time))


def get_tasks_to_do(tasks: list, mental_budget: int, physical_budget: int, time_constraint: int):
    process_start = datetime.now()
    parent_tasks = []
    for task in tasks:
        parent_task = {
            "task": task,
            "priority": calculate_current_priority(task)
        }
        parent_tasks.append(parent_task)
    #sorted_tasks = sorted(tasks, key=lambda x: x["priority"], reverse=True)
    solution = calculate_optimal_combination_of_tasks(parent_tasks, mental_budget, physical_budget, time_constraint)
    process_end = datetime.now()
    print(f"Process time: {process_end - process_start}")
    return solution

# Deduces the available time in minutes in the time of day, until 22:00
def get_time_constraint():
    now = datetime.now()
    end_of_day = now.replace(hour=END_OF_DAY_HOUR, minute=0, second=0, microsecond=0)
    print(f"Current time: {now}, End of day: {end_of_day}")
    time_diff = (end_of_day - now).total_seconds() // 60
    return time_diff

# Deduces the available mental and physical energy for the day, based on the tasks already completed and started
def get_mental_and_physical_budget() -> tuple[int, int]:
    physical_energy_spent = 0
    mental_energy_spent = 0
    completed_tasks = get_tasks_completed_today()
    for task in completed_tasks:
        physical_energy_spent += task["physical_energy_cost"]
        mental_energy_spent += task["initial_mental_energy_cost"]
        mental_energy_spent += task["initial_mental_energy_cost"]
    print(f"Physical energy spent: {physical_energy_spent}, Mental energy spent: {mental_energy_spent}")
    return (max_mental_energy - mental_energy_spent, max_physical_energy - physical_energy_spent)


def binary_add_one(binary_list: list[bool]):
    for i in range(len(binary_list)):
        binary_list[i] = not binary_list[i]
        if binary_list[i]:
            break
    return binary_list

def entire_list_binary_true(binary_list: list[bool]):
    for value in binary_list:
        if not value:
            return False
    return True

def get_weekly_tasks_to_do(tasks: list[dict]) -> dict[int, list[dict]]:
    task_by_id_dict = {task["id"]: task for task in tasks}
    solution = solve_weekly_tasks_to_do(tasks)
    # we need to convert the task ids in the solution to the corresponding task objects, and then sort them by priority
    task_solution = {}
    for day, task_ids in solution.items():
        for task_id in task_ids:
            if day not in task_solution:
                task_solution[day] = []
            task_solution[day].append(task_by_id_dict[task_id])
    return task_solution


def solve_weekly_tasks_to_do(tasks: list) -> dict[int, list[int]]:
    process_start = datetime.now()
    tasks_objs = create_task_objects_from_task_dict_for_weekly_plan(tasks)
    #sorted_tasks = sorted(tasks, key=lambda x: x["priority"], reverse=True)
    mils_solver = mils.MILS(tasks_objs, [16*60] * 7, 200, 0.25)
    pareto_solutions = mils_solver.run()
    process_end = datetime.now()
    print(f"Process time: {process_end - process_start}")
    first_solution: mils.Solution = pareto_solutions[0] if len(pareto_solutions) > 0 else None
    return invert_dict_keys_and_values(first_solution.assignments) if len(pareto_solutions) > 0 else {}

def create_task_objects_from_task_dict_for_weekly_plan(tasks: list[dict]) -> list[mils.Task]:
    task_objects = []
    for task in tasks:
        task_object = mils.Task(
            task_id=task["id"],
            duration=task["duration"],
            priorities=calculate_priorities_for_current_week(task)
        )
        task_objects.append(task_object)
    return task_objects

def calculate_priorities_for_current_week(task: dict) -> list[float]:
    priorities = []
    for day_offset in range(7):
        future_time = datetime.now().replace(
            hour=START_OF_DAY_HOUR, minute=0, second=0, microsecond=0) + timedelta(days=day_offset)
        task["priority"] = calculate_weekly_priority(task, future_time)
        priorities.append(task["priority"])
    return priorities

def invert_dict_keys_and_values(d: dict) -> dict:
    new_dict = {}
    for k, v in d.items():
        if new_dict.get(v) is None:
            new_dict[v] = [k]
        else:
            new_dict[v].append(k)
    return new_dict
