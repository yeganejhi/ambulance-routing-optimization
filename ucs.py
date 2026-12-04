# ucs.py
import heapq


def ucs_with_traffic_and_log(grid, log_filename="ucs_log.txt"):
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
    queue = []
    
    heapq.heappush(queue, (0, start[0], start[1], frozenset(), []))
    nodes_expanded = 0
    
    with open(log_filename, "w") as log_file:
        while queue:
            time_so_far, r, c, found, actions = heapq.heappop(queue)
            nodes_expanded += 1
            log_file.write(f"POP: ({r},{c}), g={time_so_far}, h=0\n")
            
            if found == victims_coords:
                log_file.write(f"Total nodes expanded: {nodes_expanded}\n")
                print(f"Cost: {time_so_far} min")
                print(f"Actions: {actions}")
                print(f"Nodes expanded: {nodes_expanded}")
                return
            
            state_key = (r, c, found)
            if state_key in visited and visited[state_key] <= time_so_far:
                continue
            visited[state_key] = time_so_far
            
            for move_name, (dr, dc) in moves.items():
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    cell = grid[nr][nc]
                    
                    if cell == 'S' or cell == 'G':
                        step_cost = 1
                        total_time = time_so_far + step_cost
                        new_actions = actions + [move_name]
                        new_found = set(found)
                        if cell == 'G':
                            new_found.add((nr,nc))
                        heapq.heappush(queue, (total_time, nr, nc, frozenset(new_found), new_actions))
                        log_file.write(f"PUSH: ({nr},{nc}), g={total_time}, h=0\n")
                    
                    elif cell == 'L':
                        cycle_time = time_so_far % 20
                        if cycle_time < 10:
                            step_cost = 1
                            total_time = time_so_far + step_cost
                            new_actions = actions + [move_name]
                            heapq.heappush(queue, (total_time, nr, nc, frozenset(found), new_actions))
                            log_file.write(f"PUSH: ({nr},{nc}), g={total_time}, h=0\n")
                        else:
                            wait_time = 20 - cycle_time
                            step_cost = wait_time + 1
                            total_time = time_so_far + step_cost
                            new_actions = actions + ['STAY']*wait_time + [move_name]
                            heapq.heappush(queue, (total_time, nr, nc, frozenset(found), new_actions))
                            log_file.write(f"PUSH: ({nr},{nc}), g={total_time}, h=0\n")
                    
                    else:  #  1-9
                        step_cost = int(cell)
                        total_time = time_so_far + step_cost
                        new_actions = actions + [move_name]
                        new_found = set(found)
                        heapq.heappush(queue, (total_time, nr, nc, frozenset(new_found), new_actions))
                        log_file.write(f"PUSH: ({nr},{nc}), g={total_time}, h=0\n")



rows, cols = map(int, input().split())
grid = []
for _ in range(rows):
    line = input().strip()
    grid.append(list(line))



ucs_with_traffic_and_log(grid, log_filename="ucs_log.txt")
