# compare.py
import subprocess, re

for name in ["in1.txt", "in2.txt", "in3.txt", "in4.txt"]:
    out = subprocess.run(["python", "astar_ucs.py"], stdin=open(name),
                         capture_output=True, text=True).stdout
    costs = list(map(int, re.findall(r"Cost: (\d+)", out)))
    nodes = list(map(int, re.findall(r"Nodes expanded: (\d+)", out)))
    ucs_n, astar_n = nodes
    print(f"{name}: cost UCS={costs[0]} A*={costs[1]} | "
          f"nodes UCS={ucs_n} A*={astar_n} | "
          f"reduction={(ucs_n - astar_n) / ucs_n * 100:.1f}%")