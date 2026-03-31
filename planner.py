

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

def calculate_current_urgency(task):
    return task["initial_urgency"]

def calculate_current_priority(task):
    return task["importance"] + calculate_current_urgency(task)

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