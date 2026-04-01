from datetime import datetime
from repository import get_function_by_id
from math import log, exp

urgency_weight = 1.0
importance_weight = 1.0

def calculate_optimal_combination_of_tasks(tasks: list, mental_budget: int, physical_budget: int, time_constraint: int):
    print("Start\n")
    print(f"Mental budget: {mental_budget}, Physical budget: {physical_budget}, Time constraint: {time_constraint}\n")
    task_size = len(tasks)
    best_solution: list[bool] = [False for _ in range(task_size)]
    best_priority = 0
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
                time_cost += task["duration"]
                if (current_mental_cost > mental_budget) or (current_physical_cost > physical_budget) or (time_cost > time_constraint):
                    exceeded = True
                    break
        print(f"Current solution: {current_solution}, exceeded: {exceeded}, priority value: {priority_value}, mental cost: {current_mental_cost}, physical cost: {current_physical_cost}, time cost: {time_cost}")
        if not exceeded and priority_value > best_priority:
            best_solution = current_solution.copy()
            best_priority = priority_value
    task_solution = []
    for i, value in enumerate(best_solution):
        if value:
            task_solution.append(tasks[i])
    print(f"\nBest solution: {best_solution}, Best priority: {best_priority}\n")
    return task_solution

def calculate_current_urgency(task, now: datetime = None) -> float:
    print(now)
    if now is None:
        now = datetime.now()
    scheduled_time = datetime.strptime(task["scheduled_time"], "%H:%M:%S").replace(year=now.year, month=now.month, day=now.day)
    print(scheduled_time)
    if now <= scheduled_time:
        return task["initial_urgency"]
    urgency_function = get_function_by_id(task["urgency_function"])
    return calculate_urgency_in_time(now, scheduled_time, task["initial_urgency"], urgency_function)

def calculate_urgency_in_time(now: datetime, scheduled_time: datetime, initial_urgency: float, urgency_function) -> float:
    time_diff = (now - scheduled_time).total_seconds() // 60 # time diff in minutes
    value = initial_urgency
    value += urgency_function["const"] 
    value += urgency_function["x1"] * time_diff 
    value += urgency_function["x2"] * (time_diff ** 2) 
    value += urgency_function["x3"] * (time_diff ** 3) 
    value += urgency_function["x4"] * (time_diff ** 4) 
    value += urgency_function["log"] * log(time_diff) if urgency_function["log"] is not 0 and time_diff > 0 else 0
    value += urgency_function["exp"] * exp(time_diff) if urgency_function["exp"] is not 0 else 0

    print(f"Time diff: {time_diff}, Urgency value: {value}")
    return value

def calculate_current_priority(task):
    return importance_weight * task["importance"] + urgency_weight * calculate_current_urgency(task, datetime.now().replace(hour=7, minute=0, second=0))

def get_tasks_to_do(tasks: list, mental_budget: int, physical_budget: int, time_constraint: int):
    parent_tasks = []
    for task in tasks:
        parent_task = {
            "task": task,
            "priority": calculate_current_priority(task)
        }
        parent_tasks.append(parent_task)
    #sorted_tasks = sorted(tasks, key=lambda x: x["priority"], reverse=True)
    return calculate_optimal_combination_of_tasks(parent_tasks, mental_budget, physical_budget, time_constraint)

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