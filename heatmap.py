import numpy as np

def generate_heatmap(events):
    grid = np.zeros((5,5))
    for e in events:
        x,y = e.get("heatmap_zone",[0,0])
        grid[x][y] += 1
    return grid.tolist()
