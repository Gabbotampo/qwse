import heapq

def minPath(grid, k):
    """
    Given a grid with N rows and N columns (N >= 2) and a positive integer k, 
    each cell of the grid contains a value. Every integer in the range [1, N * N]
    inclusive appears exactly once on the cells of the grid.

    You have to find the minimum path of length k in the grid. You can start
    from any cell, and in each step you can move to any of the neighbor cells,
    in other words, you can go to cells which share an edge with you current
    cell.
    Please note that a path of length k means visiting exactly k cells (not
    necessarily distinct).
    You CANNOT go off the grid.
    A path A (of length k) is considered less than a path B (of length k) if
    after making the ordered lists of the values on the cells that A and B go
    through (let's call them lst_A and lst_B), lst_A is lexicographically less
    than lst_B, in other words, there exist an integer index i (1 <= i <= k)
    such that lst_A[i] < lst_B[i] and for any j (1 <= j < i) we have
    lst_A[j] = lst_B[j].
    It is guaranteed that the answer is unique.
    Return an ordered list of the values on the cells that the minimum path go through.
    """
    N = len(grid)
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    
    # Priority queue: (path, current_position, visited_cells)
    # We use a tuple (path, x, y) where path is a list of values
    # We use a priority queue to always expand the lexicographically smallest path first
    heap = []
    
    # Initialize the heap with all possible starting cells
    for i in range(N):
        for j in range(N):
            heapq.heappush(heap, ( [grid[i][j]], i, j ))
    
    # To avoid revisiting the same cell in the same path, we use a visited set for each path
    # Since the path is unique, we can track visited cells in the path
    # We use a priority queue to explore the smallest paths first
    
    while heap:
        path, x, y = heapq.heappop(heap)
        if len(path) == k:
            return path
        # Explore neighbors
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < N and 0 <= ny < N:
                new_path = path + [grid[nx][ny]]
                heapq.heappush(heap, (new_path, nx, ny))
