

def calculate_optimal_combination_of_tasks(tasks: list, mental_budget: int, physical_budget: int, time_constraint: int):
    task_size = len(tasks)
    best_solution: list[bool] = [False for _ in range(task_size)]
    best_priority = 0
    current_solution = [False for _ in range(task_size)]
    needle_index = 1
    back_needle_index = 0
    while needle_index < task_size:
        back_needle_index = 0
        while back_needle_index < needle_index:
            priority_value = 0
            current_mental_cost = 0
            current_physical_cost = 0
            time_cost = 0
            current_solution[back_needle_index] = not current_solution[back_needle_index]
            back_needle_index += 1
            exceeded = False
            for i, task in enumerate(tasks):
                if current_solution[i]:
                    priority_value += task["priority"]
                    current_mental_cost += task["initial_mental_energy_cost"]
                    current_physical_cost += task["physical_energy_cost"]
                    time_cost += task["duration"]
                    if (current_mental_cost > mental_budget) and (current_physical_cost > physical_budget) and (time_cost > time_constraint):
                        exceeded = True
                        break
            if not exceeded and priority_value > best_priority:
                best_solution = current_solution.copy()
                best_priority = priority_value
        needle_index += 1
    task_solution = []
    for i, value in enumerate(best_solution):
        if value:
            task_solution.append(tasks[i])
    return task_solution

def calculate_current_urgency(task):
    return task["initial_urgency"]

def calculate_current_priority(task):
    return task["importance"] + calculate_current_priority(task)