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
    n = len(grid)
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    
    # Priority queue: (current_path, current_row, current_col, path_length)
    heap = []
    
    # Initialize heap with all possible starting cells
    for i in range(n):
        for j in range(n):
            heapq.heappush(heap, ([grid[i][j]], i, j, 1))
    
    visited = set()
    
    while heap:
        path, r, c, length = heapq.heappop(heap)
        
        # If we have found a path of length k, return it
        if length == k:
            return path
        
        # Generate next states
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n:
                new_path = path + [grid[nr][nc]]
                new_length = length + 1
                
                # Check if this state has been visited with a lexicographically smaller path
                state = (nr, nc, new_length)
                if state not in visited or new_path < visited[state]:
                    visited[state] = new_path
                    heapq.heappush(heap, (new_path, nr, nc, new_length))
    
    return []
