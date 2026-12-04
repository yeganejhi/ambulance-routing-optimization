# ga.py
import heapq
import random

def heuristic(r, c, victims, found):
    remaining = list(victims - found)
    if not remaining:
        return 0
    total_h = 0
    cur_r, cur_c = r, c
    temp = remaining[:]
    while temp:
        nearest = min(temp, key=lambda v: abs(v[0] - cur_r) + abs(v[1] - cur_c))
        d = abs(nearest[0] - cur_r) + abs(nearest[1] - cur_c)
        total_h += d
        cur_r, cur_c = nearest
        temp.remove(nearest)
    return total_h


def astar_route_time(grid, start, victims_subset):
    rows, cols = len(grid), len(grid[0])
    if not victims_subset:
        return 0.0  
    
    start_r, start_c = start
    victims = set(victims_subset)

    def h_fun(r, c, found):
        return heuristic(r, c, victims, found)

    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    found0 = frozenset()
    h0 = h_fun(start_r, start_c, found0)
    pq = [(h0, 0, start_r, start_c, found0)]
    visited = {}

    while pq:
        f, g, r, c, found = heapq.heappop(pq)

        if found == victims:
            return float(g)

        key = (r, c, found)
        if key in visited and visited[key] <= g:
            continue
        visited[key] = g

        for dr, dc in moves:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                cell = grid[nr][nc]
                new_found = found
                step_cost = None

                if (nr, nc) in victims:
                    step_cost = 1
                    new_found = frozenset(set(found) | {(nr, nc)})

                elif cell == 'S' or cell == 'G':
                    step_cost = 1

                elif cell == 'L':
                    cycle_time = g % 20
                    if cycle_time < 10:
                        step_cost = 1  
                    else:
                        wait_time = 20 - cycle_time
                        step_cost = wait_time + 1

                elif cell.isdigit():
                    step_cost = int(cell)
                else:
                    continue

                new_g = g + step_cost
                h = h_fun(nr, nc, new_found)
                heapq.heappush(pq, (new_g + h, new_g, nr, nc, new_found))

    return None


def evaluate_assignment(chromosome, grid, ambulances, victims):
    num_ambulances = len(ambulances)
    ambulance_victims = [set() for _ in range(num_ambulances)]

    for vidx, ambidx in enumerate(chromosome):
        ambulance_victims[ambidx].add(victims[vidx])

    times = []
    max_time = 0.0

    for a_idx, start in enumerate(ambulances):
        subset = ambulance_victims[a_idx]
        if not subset:
            t = 0.0
        else:
            t = astar_route_time(grid, start, subset)
            if t is None:
                t = 1e9
        times.append(t)
        if t > max_time:
            max_time = t

    return max_time, times


def fitness_from_makespan(makespan):
    return 1.0 / (1.0 + makespan)


def tournament_select(pop, fitnesses, k=3):
    best_idx = None
    for _ in range(k):
        i = random.randrange(len(pop))
        if best_idx is None or fitnesses[i] > fitnesses[best_idx]:
            best_idx = i
    return best_idx


def crossover(parent1, parent2):
    if len(parent1) <= 1:
        return parent1[:], parent2[:]
    i = random.randint(1, len(parent1) - 1)
    j = random.randint(i, len(parent1) - 1)
    c1 = parent1[:i] + parent2[i:j] + parent1[j:]
    c2 = parent2[:i] + parent1[i:j] + parent2[j:]
    return c1, c2


def mutate(chrom, num_ambulances, mutation_rate=0.1):
    for i in range(len(chrom)):
        if random.random() < mutation_rate:
            old = chrom[i]
            choices = [a for a in range(num_ambulances) if a != old]
            if choices:
                chrom[i] = random.choice(choices)


def run_ga(grid, pop_size=40, generations=60, crossover_rate=0.8,
           mutation_rate=0.1, seed=0):

    random.seed(seed)

    rows, cols = len(grid), len(grid[0])

    ambulances = []
    victims = []
    for r in range(rows):
        for c, ch in enumerate(grid[r]):
            if ch == 'S':
                ambulances.append((r, c))
            elif ch == 'G':
                victims.append((r, c))

    num_ambulances = len(ambulances)
    num_victims = len(victims)

    pop = []
    for _ in range(pop_size):
        chrom = [random.randrange(num_ambulances) for _ in range(num_victims)]
        pop.append(chrom)

    best_chrom = None
    best_makespan = None
    best_times = None

    for gen in range(generations):
        fitnesses = []
        for chrom in pop:
            m, times = evaluate_assignment(chrom, grid, ambulances, victims)
            fit = fitness_from_makespan(m)
            fitnesses.append(fit)

            if best_makespan is None or m < best_makespan:
                best_makespan = m
                best_chrom = chrom[:]
                best_times = times

        new_pop = []
        new_pop.append(best_chrom[:])

        while len(new_pop) < pop_size:
            i1 = tournament_select(pop, fitnesses)
            i2 = tournament_select(pop, fitnesses)
            p1, p2 = pop[i1], pop[i2]

            if random.random() < crossover_rate:
                c1, c2 = crossover(p1, p2)
            else:
                c1, c2 = p1[:], p2[:]

            mutate(c1, num_ambulances, mutation_rate)
            mutate(c2, num_ambulances, mutation_rate)

            new_pop.append(c1)
            if len(new_pop) < pop_size:
                new_pop.append(c2)

        pop = new_pop

    return best_chrom, best_makespan, best_times, ambulances, victims


def print_solution(best_chrom, best_makespan, best_times, ambulances, victims):
    num_ambulances = len(ambulances)
    num_victims = len(victims)

    assigned_idxs = [[] for _ in range(num_ambulances)]
    for vidx, ambidx in enumerate(best_chrom):
        assigned_idxs[ambidx].append(vidx)

    print(f"Best makespan (minutes): {best_makespan:.2f}")
    for a_idx, (r, c) in enumerate(ambulances):
        incidents = [f"I{vidx + 1}" for vidx in assigned_idxs[a_idx]]
        coords = [victims[vidx] for vidx in assigned_idxs[a_idx]]
        print(f"  S{a_idx + 1} at ({r}, {c}) assigned incidents: {incidents} -> coords: {coords}")

    for a_idx, t in enumerate(best_times):
        count = len(assigned_idxs[a_idx])
        print(f"  S{a_idx + 1} route time = {t:.1f} minutes (visiting {count} incidents)")


    
rows, cols = map(int, input().split())
grid = []
for _ in range(rows):
    line = input().strip()
    grid.append(list(line))

best_chrom, best_makespan, best_times, ambulances, victims = run_ga(
    grid,
    pop_size=40,
    generations=80,
    crossover_rate=0.8,
    mutation_rate=0.1,
    seed=0
)

print_solution(best_chrom, best_makespan, best_times, ambulances, victims)

