import random
import copy

class Task:
    def __init__(self, task_id, duration, priorities: list[float]):
        self.task_id = task_id
        self.duration = duration
        self.priorities = priorities  # List of 7 priorities, one for each knapsack

class Solution:
    def __init__(self, num_knapsacks):
        self.num_knapsacks = num_knapsacks
        self.assignments = {} # task_id -> knapsack_id (-1 if unassigned)
        self.knapsack_durations = [0] * num_knapsacks
        self.knapsack_priorities = [0] * num_knapsacks

    def assign(self, task, knapsack_id):
        self.assignments[task.task_id] = knapsack_id
        self.knapsack_durations[knapsack_id] += task.duration
        self.knapsack_priorities[knapsack_id] += task.priorities[knapsack_id]

    def remove(self, task):
        k_id = self.assignments.get(task.task_id, -1)
        if k_id != -1:
            self.knapsack_durations[k_id] -= task.duration
            self.knapsack_priorities[k_id] -= task.priorities[k_id]
            self.assignments[task.task_id] = -1

    def copy(self):
        new_sol = Solution(self.num_knapsacks)
        new_sol.assignments = self.assignments.copy()
        new_sol.knapsack_durations = self.knapsack_durations.copy()
        new_sol.knapsack_priorities = self.knapsack_priorities.copy()
        return new_sol

    def dominates(self, other):
        """ Pareto dominance check: True if this solution dominates 'other' """
        better_in_at_least_one = False
        for v1, v2 in zip(self.knapsack_priorities, other.knapsack_priorities):
            if v1 < v2:
                return False
            if v1 > v2:
                better_in_at_least_one = True
        return better_in_at_least_one

class MILS:
    def __init__(self, tasks: list[Task], capacities: list[int], max_iterations=100, perturbation_strength=0.2):
        self.tasks = tasks
        self.capacities = capacities
        self.num_knapsacks = len(capacities)
        self.max_iterations = max_iterations
        self.perturbation_strength = perturbation_strength
        self.pareto_archive: list[Solution] = []

    def update_archive(self, solution):
        """ Updates the Pareto archive with a new solution """
        is_dominated = False
        for archived_sol in self.pareto_archive:
            if archived_sol.dominates(solution):
                is_dominated = True
                break
        
        if not is_dominated:
            # Remove solutions in archive that are dominated by the new solution
            self.pareto_archive = [sol for sol in self.pareto_archive if not solution.dominates(sol)]
            self.pareto_archive.append(solution.copy())

    def greedy_randomized_construction(self, alfa=0.1):
        """ Phase 1: Construct a valid initial solution semi-randomly """
        sol = Solution(self.num_knapsacks)
        unassigned_tasks = sorted(self.tasks, key=lambda t: sum(t.priorities)/(t.duration * 7 if t.duration > 0 else 1), reverse=True) # Sort by max priority
        restricted_candidate_list_size = max(1, int(len(unassigned_tasks) * alfa))
        restricted_candidate_list = unassigned_tasks[:restricted_candidate_list_size]
        out_of_restricted_list = unassigned_tasks[restricted_candidate_list_size:]
        random.shuffle(restricted_candidate_list) # Randomize insertion order

        for task in restricted_candidate_list:
            sol.assignments[task.task_id] = -1
            # Evaluate the best valid knapsack for this task (Greedy aspect)
            best_k, best_priority = -1, -1
            
            # Evaluate all possible insertions
            valid_knapsacks = [
                k for k in range(self.num_knapsacks) 
                if sol.knapsack_durations[k] + task.duration <= self.capacities[k]
            ]
            
            if valid_knapsacks:
                # Randomly pick among the top choices to add variation (GRASP logic)
                best_k = random.choice(valid_knapsacks)
                sol.assign(task, best_k)

        for task in out_of_restricted_list:
            sol.assignments[task.task_id] = -1
                
        return sol

    def local_search(self, solution, beta=0.5):
        """ Phase 2: Refine solution to local optimum (Add/Swap movements) """
        improved = True
        aux_sol = solution.copy()
        marked = [0] * len(self.tasks) # To track which tasks have been considered for moves
        
        #while sum(marked) < len(self.tasks):
        #    aux_sol = solution.copy()

        #    unassigned_tasks = [t for t in self.tasks if aux_sol.assignments[t.task_id] == -1]
        #    assigned_tasks = [t for t in self.tasks if aux_sol.assignments[t.task_id] != -1]



        while improved:
            improved = False
            unassigned_tasks = [t for t in self.tasks if aux_sol.assignments[t.task_id] == -1]
            assigned_tasks = [t for t in self.tasks if aux_sol.assignments[t.task_id] != -1]
            
            # Attempt 1: Insert unassigned tasks if capacity allows
            for task in unassigned_tasks:
                for k in range(self.num_knapsacks):
                    if aux_sol.knapsack_durations[k] + task.duration <= self.capacities[k]:
                        aux_sol.assign(task, k)
                        improved = True
                        break # Go to next task if assigned
            
            # Attempt 2: Swap assigned task to a different knapsack to yield higher priority
            if not improved:
                for task in assigned_tasks:
                    current_k = aux_sol.assignments[task.task_id]
                    for k in range(self.num_knapsacks):
                        if k != current_k:
                            # Check if valid and yields better priority in new knapsack
                            if aux_sol.knapsack_durations[k] + task.duration <= self.capacities[k] and \
                               task.priorities[k] > task.priorities[current_k]:
                                aux_sol.remove(task)
                                aux_sol.assign(task, k)
                                improved = True
                                break

        return aux_sol

    def perturbation(self, solution):
        """ Phase 3: Escape local minimum by mutating the solution """
        perturbed_sol = solution.copy()
        assigned_tasks = [t for t in self.tasks if perturbed_sol.assignments[t.task_id] != -1]
        
        # Remove a percentage of tasks randomly
        num_to_remove = int(len(assigned_tasks) * self.perturbation_strength)
        tasks_to_remove = random.sample(assigned_tasks, num_to_remove)
        
        for task in tasks_to_remove:
            perturbed_sol.remove(task)
            
        return perturbed_sol

    def run(self):
        """ Main MILS loop as described in the paper """
        # Step 1: Initialization
        s = self.greedy_randomized_construction()
        s = self.local_search(s)
        self.update_archive(s)
        
        # Iterated Local Search Loop
        for iteration in range(self.max_iterations):
            # Perturbation
            s_prime = self.perturbation(s)
            
            # Local Search
            s_double_prime = self.local_search(s_prime)
            
            # Update Pareto Archive
            self.update_archive(s_double_prime)
            
            # Acceptance Criterion: Typically, MILS accepts the new solution if it
            # helps diversity or is non-dominated relative to the current 's'
            if s_double_prime.dominates(s) or random.random() < 0.3: # 30% chance to accept sideways moves
                s = s_double_prime

        return self.pareto_archive

def invert_dict_keys_and_values(d: dict) -> dict:
    new_dict = {}
    for k, v in d.items():
        if new_dict.get(v) is None:
            new_dict[v] = [k]
        else:
            new_dict[v].append(k)
    return new_dict

# ==========================================
# Example Usage
# ==========================================
if __name__ == "__main__":
    NUM_KNAPSACKS = 7
    NUM_TASKS = 20
    
    # Randomly initialize 7 knapsacks (e.g. 7 workers with different time budgets)
    capacities = [random.randint(40, 60) for _ in range(NUM_KNAPSACKS)]
    
    # Initialize tasks with uniform duration, but highly variable priority across knapsacks
    tasks = []
    for i in range(NUM_TASKS):
        duration = random.randint(5, 15)
        # Priority variations reflect that the task is better suited for certain knapsacks
        priorities = [random.randint(10, 100) for _ in range(NUM_KNAPSACKS)]
        tasks.append(Task(task_id=i, duration=duration, priorities=priorities))

    print("Running MILS Algorithm...")
    mils_solver = MILS(tasks, capacities, max_iterations=200, perturbation_strength=0.25)
    pareto_front = mils_solver.run()

    print(f"\nDiscovered {len(pareto_front)} non-dominated solutions in the Pareto Archive.")
    for idx, sol in enumerate(pareto_front):
        print(f"Solution {idx+1} -> Total Priorities per Knapsack: {sol.knapsack_priorities}")

    first_solution: Solution = pareto_front[0]
    print(f"First solution: {invert_dict_keys_and_values(first_solution.assignments)}")