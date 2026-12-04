# astar_ucs.py
import heapq

class TrafficSearch:
    def __init__(self, grid):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.start = None
        self.victims = set()

        for r in range(self.rows):
            for c in range(self.cols):
                if grid[r][c] == 'S':
                    self.start = (r, c)
                if grid[r][c] == 'G':
                    self.victims.add((r, c))

        self.moves = {
            'UP': (-1, 0),
            'DOWN': (1, 0),
            'LEFT': (0, -1),
            'RIGHT': (0, 1),
            'STAY': (0, 0)
        }

    def heuristic(self, r, c, found):
        remaining = list(self.victims - found)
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

    def run_ucs(self, log_filename="ucs_log.txt"):
        visited = dict()
        queue = []

        heapq.heappush(queue, (0, self.start[0], self.start[1], frozenset(), []))
        nodes_expanded = 0

        with open(log_filename, "w") as log_file:
            while queue:
                time_so_far, r, c, found, actions = heapq.heappop(queue)
                nodes_expanded += 1

                log_file.write(f"POP: ({r},{c}), g={time_so_far}, h=0\n")

                if found == self.victims:
                    log_file.write(f"Total nodes expanded: {nodes_expanded}\n")
                    print("===== UCS Result =====")
                    print(f"Cost: {time_so_far} min")
                    print(f"Actions: {actions}")
                    print(f"Nodes expanded: {nodes_expanded}")
                    return

                state_key = (r, c, found)
                if state_key in visited and visited[state_key] <= time_so_far:
                    continue
                visited[state_key] = time_so_far

                for move_name, (dr, dc) in self.moves.items():
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        cell = self.grid[nr][nc]

                        if cell == 'S' or cell == 'G':
                            step_cost = 1
                            total_time = time_so_far + step_cost
                            new_actions = actions + [move_name]
                            new_found = set(found)
                            if cell == 'G':
                                new_found.add((nr, nc))

                            heapq.heappush(queue, (total_time, nr, nc,
                                                   frozenset(new_found), new_actions))
                            log_file.write(f"PUSH: ({nr},{nc}), g={total_time}, h=0\n")

                        elif cell == 'L':
                            cycle_time = time_so_far % 20
                            if cycle_time < 10:
                                step_cost = 1
                                total_time = time_so_far + step_cost
                                new_actions = actions + [move_name]
                            else:
                                wait_time = 20 - cycle_time
                                step_cost = wait_time + 1
                                total_time = time_so_far + step_cost
                                new_actions = actions + ['STAY'] * wait_time + [move_name]

                            heapq.heappush(queue, (total_time, nr, nc,
                                                   frozenset(found), new_actions))
                            log_file.write(f"PUSH: ({nr},{nc}), g={total_time}, h=0\n")

                        else:
                            step_cost = int(cell)
                            total_time = time_so_far + step_cost
                            new_actions = actions + [move_name]

                            heapq.heappush(queue, (total_time, nr, nc,
                                                   frozenset(found), new_actions))
                            log_file.write(f"PUSH: ({nr},{nc}), g={total_time}, h=0\n")

    def run_astar(self, log_filename="astar_log.txt"):
        visited = dict()
        pq = []

        h0 = self.heuristic(self.start[0], self.start[1], frozenset())
        heapq.heappush(pq, (h0, 0, self.start[0], self.start[1], frozenset(), []))

        nodes_expanded = 0

        with open(log_filename, "w") as log_file:
            while pq:
                f, g, r, c, found, actions = heapq.heappop(pq)
                nodes_expanded += 1

                log_file.write(f"POP: ({r},{c}), g={g}, h={f-g}\n")

                if found == self.victims:
                    log_file.write(f"Total nodes expanded: {nodes_expanded}\n")
                    print("\n===== A* Result =====")
                    print(f"Cost: {g} min")
                    print(f"Actions: {actions}")
                    print(f"Nodes expanded: {nodes_expanded}")
                    return

                state_key = (r, c, found)
                if state_key in visited and visited[state_key] <= g:
                    continue
                visited[state_key] = g

                for move_name, (dr, dc) in self.moves.items():
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        cell = self.grid[nr][nc]

                        if cell in ['S', 'G']:
                            step_cost = 1
                            new_g = g + step_cost
                            new_found = set(found)
                            if cell == 'G':
                                new_found.add((nr, nc))

                            h = self.heuristic(nr, nc, frozenset(new_found))
                            new_f = new_g + h

                            heapq.heappush(pq, (new_f, new_g, nr, nc,
                                                frozenset(new_found),
                                                actions + [move_name]))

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
                                new_actions = actions + ['STAY'] * wait_time + [move_name]

                            h = self.heuristic(nr, nc, found)
                            new_f = new_g + h

                            heapq.heappush(pq, (new_f, new_g, nr, nc, found, new_actions))
                            log_file.write(f"PUSH: ({nr},{nc}), g={new_g}, h={h}\n")

                        else:
                            step_cost = int(cell)
                            new_g = g + step_cost

                            h = self.heuristic(nr, nc, found)
                            new_f = new_g + h

                            heapq.heappush(pq, (new_f, new_g, nr, nc, found,
                                                actions + [move_name]))
                            log_file.write(f"PUSH: ({nr},{nc}), g={new_g}, h={h}\n")


if __name__ == "__main__":
    rows, cols = map(int, input().split())
    grid = [list(input().strip()) for _ in range(rows)]

    solver = TrafficSearch(grid)

    solver.run_ucs("ucs_log.txt")
    solver.run_astar("astar_log.txt")
