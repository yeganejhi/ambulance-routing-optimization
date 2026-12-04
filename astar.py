# astar.py
import heapq

# default heuristic
def heuristic(r, c, victims, found):
    remaining = victims - found
    if not remaining:
        return 0
    return max(abs(r - vr) + abs(c - vc) for vr, vc in remaining)

# alternative heuristic (not admissible)
# def heuristic(r, c, victims, found):
#     remaining = list(victims - found)
#     if not remaining:
#         return 0
    
#     total_h = 0
#     cur_r, cur_c = r, c
#     temp = remaining[:]

#     while temp:
#         nearest = min(temp, key=lambda v: abs(v[0] - cur_r) + abs(v[1] - cur_c))
#         d = abs(nearest[0] - cur_r) + abs(nearest[1] - cur_c)
#         total_h += d

#         cur_r, cur_c = nearest
#         temp.remove(nearest)

#     return total_h


def astar_with_traffic_and_log(grid, log_filename="astar_log.txt"):
    rows, cols = len(grid), len(grid[0])
    
    start = None
    victims_coords = set()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 'S':
                start = (r, c)
            if grid[r][c] == 'G':
                victims_coords.add((r, c))
    
    moves = {'UP': (-1,0), 'DOWN': (1,0), 'LEFT': (0,-1), 'RIGHT': (0,1), 'STAY': (0,0)}
    
    visited = dict()
    pq = []

    h0 = heuristic(start[0], start[1], victims_coords, frozenset())
    heapq.heappush(pq, (h0, 0, start[0], start[1], frozenset(), []))

    nodes_expanded = 0
    
    with open(log_filename, "w") as log_file:

        while pq:
            f, g, r, c, found, actions = heapq.heappop(pq)
            nodes_expanded += 1
            
            log_file.write(f"POP: ({r},{c}), g={g}, h={f-g}\n")

            if found == victims_coords:
                log_file.write(f"Total nodes expanded: {nodes_expanded}\n")
                print(f"Cost: {g} min")
                print(f"Actions: {actions}")
                print(f"Nodes expanded: {nodes_expanded}")
                return
            
            state_key = (r, c, found)
            if state_key in visited and visited[state_key] <= g:
                continue
            visited[state_key] = g
            
            for move_name, (dr, dc) in moves.items():
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:

                    cell = grid[nr][nc]

                    if cell == 'S' or cell == 'G':
                        step_cost = 1
                        new_g = g + step_cost
                        new_found = set(found)
                        if cell == 'G':
                            new_found.add((nr, nc))

                        h = heuristic(nr, nc, victims_coords, frozenset(new_found))
                        new_f = new_g + h

                        heapq.heappush(pq, (new_f, new_g, nr, nc, frozenset(new_found), actions + [move_name]))
                        log_file.write(f"PUSH: ({nr},{nc}), g={new_g}, h={h}\n")


                    elif cell == 'L':
                        cycle_time = g % 20
                        if cycle_time < 10:
                            step_cost = 1
                            new_g = g + step_cost
                            new_actions = actions + [move_name]

                        else:
                            wait_time = 20 - cycle_time
                            step_cost = wait_time + 1
                            new_g = g + step_cost
                            new_actions = actions + ['STAY']*wait_time + [move_name]

                        h = heuristic(nr, nc, victims_coords, found)
                        new_f = new_g + h

                        heapq.heappush(pq, (new_f, new_g, nr, nc, found, new_actions))
                        log_file.write(f"PUSH: ({nr},{nc}), g={new_g}, h={h}\n")


                    else:
                        step_cost = int(cell)
                        new_g = g + step_cost

                        h = heuristic(nr, nc, victims_coords, found)
                        new_f = new_g + h

                        heapq.heappush(pq, (new_f, new_g, nr, nc, found, actions + [move_name]))
                        log_file.write(f"PUSH: ({nr},{nc}), g={new_g}, h={h}\n")



rows, cols = map(int, input().split())
grid = []
for _ in range(rows):
    line = input().strip()
    grid.append(list(line))



astar_with_traffic_and_log(grid, log_filename="astar_log.txt")