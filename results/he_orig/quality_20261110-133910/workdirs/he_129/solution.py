from heapq import heappush, heappop
from collections import deque

def minPath(grid, k):
    """
    Given a grid with N rows and N columns (N >= 2) and a positive integer k, 
    each cell of the grid contains a value. Every integer in the range [1, N * N]
    inclusive appears exactly once on the cells of the grid.

    You have to find the minimum path of length k in the grid. You can start
    from any cell, and in each step you can move to any of the neighbor cells,
    in other words, you can go to cells which share an edge with your current
    cell.
    Please note that a path of length k means visiting exactly k cells (not
    necessarily distinct).
    You CANNOT go off the grid.
    A path A (of length k) is considered less than a path B (of length k) if
    after making the ordered lists of the values on the cells that A and B go
    through (let's call them lst_A and lst_B), lst_A is lexicographically less
    than lst_B, in other words, there exist an integer index i (1 <= i <= k)
    such that lst_A[i] < lst_B[i] and for any j (1 <= j < i) we have
    lst.
    It is guaranteed that the answer is unique.
    Return an ordered list of the values on the cells that the minimum path go through.
    """
    N = len(grid)
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    # Priority queue: (path, current_row, current_col, steps_taken)
    pq = []
    
    # Initialize with all possible starting positions
    for i in range(N):
        for j in range(N):
            path = [grid[i][j]]
            heappush(pq, (path, i, j, 1))
    
    # Visited set to avoid revisiting the same state (path, position)
    visited = set()
    
    while pq:
        path, r, c, steps = heappop(pq)
        
        # If we have found a path of length k, return it
        if steps == k:
            return path
        
        # Generate all possible next moves
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < N and 0 <= nc < N:
                new_path = path + [grid[nr][nc]]
                state = (tuple(new_path), nr, nc)
                if state not in visited:
                    visited.add(state)
                    heappush(pq, (new_path, nr, nc, steps + 1))
