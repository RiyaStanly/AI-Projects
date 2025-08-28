import numpy as np
import random
import math
from collections import defaultdict


# Calculate factorial
def fact(n):
    if n == 0 or n==1:
        return 1
    res = 1
    
    for i in range(2, n+1):
        res = res * i
        
    return res

# Calculate nCr
def nCr(n, r):

    return int((fact(n) / (fact(r) 
                * fact(n - r))))


# Initializing the initial solution of size N * k. This is a random solution.
def initialize_random_solution(N, k):
    matrix = np.random.randint(2, size=(N, k))

    return matrix

# Evaluate the solution by counting the number of uncovered combinations in each N x t sub-array
def objective_function(solution):
    N, k = solution.shape
    missing_combinations = 0

    # Iterate over all possible pairs and see which combinations are not covered
    for i in range(k - 1):
        for j in range(i + 1, k):
            combinations = set()
            for row in solution:
                combinations.add((row[i], row[j]))
            # Count the missing combinations out of the 4 possible for t=2 and v=2
            # Here I have taken 4 because we know the combinations are 00, 01, 10, 11
            missing_combinations += 4 - len(combinations)
    return missing_combinations

# Generate neighboring solutions by flipping a random bit in the matrix and evaluating them
def generate_neighbors(solution):
    N, k = solution.shape
    j = random.randint(0, k - 1)  # Randomly select a column
    neighbors = []
    for i in range(N):
        neighbor = solution.copy()
        neighbor[i, j] = 1 - neighbor[i, j]  # Flip the bit
        neighbors.append((neighbor, objective_function(neighbor)))

    # I'll return the neighbor which has low cost
    return min(neighbors, key=lambda x: x[1]) 


# This is where the core simulated annealing mechanism happens
def simulated_annealing(N, k, v, t):

    T = k # initial temperature

    alpha = 0.99  # alpha for cooling

    frozen_factor = (v ** t) * nCr(k, t) # frozen factor calculation
    min_temperature = 0

    current_solution = initialize_random_solution(N, k)
    current_cost = objective_function(current_solution)

    best_solution = current_solution
    best_cost = current_cost
    iterations = 0
    frozen_count = 0

    # Start the annealing process
    while T > min_temperature:
        iterations += 1
        neighbor, neighbor_cost = generate_neighbors(current_solution) # get best neighors based on the cost.
        delta = neighbor_cost - current_cost

        
        # Acceptance condition
        if delta < 0:
            current_solution = neighbor
            current_cost = neighbor_cost
        else:
            acceptance_probability = np.exp(-delta / T)    # Accept the bad move with some probability
            if random.random() < acceptance_probability:
                current_solution = neighbor
                current_cost = neighbor_cost

        # Update best solution found
        if current_cost < best_cost:
            best_solution = current_solution
            best_cost = current_cost
            frozen_count = 0  # Reset frozen counter when improvement is found
        else:
            frozen_count += 1

        T *= alpha  # Cooling down the temperature

        if best_cost == 0:
            return best_solution, iterations, "Solution found"
        if frozen_count >= frozen_factor:
            return best_solution, iterations, "Frozen"

    return best_solution, iterations, "Final temperature reached"



def find_min_N(N, k, v, t):
    
    best_solution = None
    best_iterations = None
    best_stopping_criteria = None


    # Core idea is to reduce N until we don't get the solution
    while N > 1:
        solution, iterations, stopping_criteria = simulated_annealing(N, k, v, t)
        if objective_function(solution) == 0:
            best_solution = solution
            best_iterations = iterations
            best_stopping_criteria = stopping_criteria

            N -= 1   # If we get the solution, decrease N and again apply SA

        
        else: 
            N += 1   # If we don't find the solution, return the previous N
            break

    if best_solution is not None:
        return N, best_solution, best_iterations, best_stopping_criteria
    
    else:
        return None, None, iterations, stopping_criteria
    


if __name__ == "__main__":
    
    k_values = [5,6,7]
    runs = 30

    results = defaultdict(list)
    
    for k in k_values:
        v = 2
        t = 2
        
        # I'll start form the upper bound of N and decrease N untill I don't find a solution
        # N = v^t * log(kCt) base v
        N = math.ceil((v ** t) * (math.log(nCr(k, t)) / math.log(v)))

        success = 0
        total_iterations = 0
        stop_criteria_count = defaultdict(int, {"Solution found": 0, "Frozen": 0, "Final temperature reached": 0}) 
        best_N = []
        best_solutions = []

        # For each value of k, the loop runs for 30 runs
        for i in range(runs):
            optimal_N, solution, iterations, stopping_criteria = find_min_N(N, k, v, t)
            stop_criteria_count[stopping_criteria] += 1
            total_iterations += iterations
            best_N.append(optimal_N)
            best_solutions.append(solution)

            # The solutions might be different because of the random initialization
            if solution is not None:
                success += 1
                print(f"Fo k = {k}, started from N = {N} and the optimal N is: {optimal_N}")
                print(f"Number of iterations: {iterations}")
                print(f"Stopping criteria: {stopping_criteria}")
                print(f"Best Solution is: ")
                print(solution)

            else:
                print(f"No Solution found")
                print(f"Number of iterations: {iterations}")
                print(f"Stopping criteria: {stopping_criteria}")

            print("\n")

        avg_iterations = total_iterations // runs
        results[k].append({
            "Optimal_N": best_N,
            "Solutions": best_solutions,
            "successes": success,
            "avg_iterations": avg_iterations,
            "stop_criteria": dict(stop_criteria_count),
            "solutions_found": success
        })

        print("*" * 40)

        
    print("\n")

    # Final Statistics
    for k in k_values:
        result = results[k][0]
        min_index = result['Optimal_N'].index(min(result['Optimal_N']))

        print(f"\nSummary for k = {k}:")
        print(f"Successes: {result['successes']}/{runs}")
        print(f"Average number of iterations: {result['avg_iterations']}")
        print(f"Stopping criteria occurrences: {result['stop_criteria']}")
        print(f"Number of solutions found: {result['solutions_found']}/{runs}")
        print(f"Optimal N: {result['Optimal_N'][min_index]}")
        print(f"Example Solution: ")
        print(f"{result['Solutions'][min_index]}")

        print("*" * 40)




