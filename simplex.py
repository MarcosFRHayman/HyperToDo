import numpy as np
from scipy.optimize import linprog, OptimizeResult

# Example problem: Maximize z = 8x + 5y
# Constraints:
# x + y <= 6
# 9x + 5y <= 45
# x, y >= 0

# The linprog function minimizes, so we negate the objective function coefficients
c = np.array([-8, -5]) # Minimize -8x - 5y is the same as maximize 8x + 5y

# Inequality constraints matrix (A_ub) and vector (b_ub)
A_ub = np.array([[1, 1], [9, 5]])
b_ub = np.array([6, 45])

# Variable bounds (default is [0, None] for all variables)
# bounds can also be specified individually, e.g., bounds=[(0, None), (0, None)]

# Solve the linear program using the 'simplex' method
res: OptimizeResult = linprog(c, A_ub=A_ub, b_ub=b_ub, method='highs')

# Print the results
print(res)
# The optimal objective value must be multiplied by -1 for the original maximization problem
if res.success:
    print(f"Optimal value (maximized): {-res.fun}")
    print(f"Optimal variables: x={res.x[0]}, y={res.x[1]}")
