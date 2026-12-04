# Ambulance Routing System

An AI-based routing system for emergency ambulances in a traffic-aware grid map.
The project implements three modules: **Uninformed Search (UCS)**, **Informed Search (A\*)**,
and a **Genetic Algorithm** for assigning victims across multiple ambulances.

## Problem Description

The map is a rectangular grid where each cell is one of:

| Symbol | Meaning |
|--------|---------|
| `S` | Ambulance start position (entering costs 1 min) |
| `G` | Victim location (entering costs 1 min) |
| `L` | Traffic light, 20-min cycle: 10 min green (cost 1), then 10 min red (cost 10) |
| `1`–`9` | Traffic delay: minutes needed to enter the cell |

**Allowed actions:** `UP`, `DOWN`, `LEFT`, `RIGHT`, `STAY` (STAY costs 1 min).
Leaving the map is not allowed. The goal is to reach **all** victims in minimum total time.

### Example

```
S 3 G 7 1
L 8 L 6 1
G 1 2 7 G
2 9 L L L
5 L G 1 L
```

## Project Structure

```
.
├── ucs.py        # Scenario 1: Uninformed search (Uniform Cost Search)
├── astar.py      # Scenario 2: Informed search (A*)
├── astar_ucs.py  # Class-based solver running both UCS and A* for comparison
├── ga.py         # Scenario 3: Genetic Algorithm for multi-ambulance assignment
└── README.md
```

## Scenarios

### Scenario 1 — Uninformed Search (UCS)
The ambulance knows only the map costs, not victim coordinates. Goal-checking happens when a state is **popped**.

**Why UCS?**
- Edge costs are non-uniform (1–9, plus traffic-light waiting), so **BFS/DFS** are not cost-optimal.
- **DFS** is neither complete in the presence of cycles without care nor optimal.
- **Depth-Limited / Iterative Deepening** optimize depth, not cost.
- **UCS** expands nodes in order of path cost `g`, so it is **complete and optimal**.

The state is `(row, col, visited_victims)`, and time is part of `g`, so the traffic-light phase is derived from `g % 20`.

### Scenario 2 — Informed Search (A\*)
Full map knowledge is available. A\* uses `f = g + h`.

**Heuristic:** a greedy nearest-victim chain of Manhattan distances, assuming every cell costs 1.

> **Note on admissibility:** the nearest-neighbor chain sum can *overestimate* the true
> remaining cost in some maps (it is a greedy TSP-like path, not a lower bound). The strictly
> admissible alternative is
> `h = max(Manhattan distance to each remaining victim)`
> (kept as the commented "default" version in `astar.py`).
> Please verify which one you want to submit.

### Scenario 3 — Genetic Algorithm
Assigns victims to ambulances to **minimize the makespan** (the maximum route time among ambulances).

| GA Component | Implementation |
|---|---|
| Genotype | List where index = victim, value = assigned ambulance |
| Initial population | Random assignments |
| Fitness | `1 / (1 + makespan)`, route times computed using A\* |
| Selection | Tournament selection (k=3) |
| Crossover | Two-point crossover |
| Mutation | Random reassignment of a victim to another ambulance |
| Replacement | Generational with elitism (best chromosome preserved) |
| Termination | Fixed number of generations |

## How to Run

All scripts read from standard input.

**Input format:**
```
<rows> <cols>
<map row 1>
...
<map row n>
```

**Scenario 1 (UCS):**
```bash
python ucs.py < input.txt
```

**Scenario 2 (A\*):**
```bash
python astar.py < input.txt
```

**UCS vs A\* comparison:**
```bash
python astar_ucs.py < input.txt
```

**Scenario 3 (GA):**
```bash
python ga.py < input.txt
```

### Sample input & output

```
5 5
93G9S
L8L11
G92LG
29LL9
2LG1L
```

```
Cost: 24 min
Actions: ['DOWN', 'DOWN', 'LEFT', ...]
Nodes expanded: ...
```

## Logs

Scenarios 1 and 2 write a detailed search log:

- `ucs_log.txt` — POP/PUSH records with `g` and `h` values
- `astar_log.txt` — POP/PUSH records with `g` and `h` values

Each log ends with the total number of expanded nodes, which allows comparing the
efficiency of informed vs. uninformed search.

## Requirements

- Python 3.8+
- No external dependencies (uses only `heapq` and `random`)

## Author

Your Name — AI Course Project