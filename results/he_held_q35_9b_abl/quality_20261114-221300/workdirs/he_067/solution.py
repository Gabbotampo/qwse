def fruit_distribution(s, n):
    """
    In this task, you will be given a string that represents a number of apples and oranges 
    that are distributed in a basket of fruit this basket contains 
    apples, oranges, and mango fruits. Given the string that represents the total number of 
    the oranges and apples and an integer that represent the total number of the fruits 
    in the basket return the number of the mango fruits in the basket.
    for examble:
    fruit_distribution("5 apples and 6 oranges", 19) ->19 - 5 - 6 = 8
    fruit_distribution("0 apples and 1 oranges",3) -> 3 - 0 - 1 = 2
    fruit_distribution("2 apples and 3 oranges", 100) -> 100 - 2 - 3 = 95
    fruit_distribution("100 apples and 1 oranges",120) -> 120 - 100 - 1 = 19
    """
    # Split the string by " and " to separate the two known fruit counts
    parts = s.split(" and ")
    
    # Initialize counters for apples and oranges
    apples = 0
    oranges = 0
    
    # Process the first part (apples)
    if parts[0].endswith("apples"):
        apples = int(parts[0].replace("apples", ""))
    elif parts[0].endswith("orange"):
        # Handle singular "orange" if present
        oranges = int(parts[0].replace("orange", ""))
    
    # Process the second part (oranges)
    if parts[1].endswith("apples"):
        # Handle case where second part is apples (e.g., "100 apples and ...")
        apples = int(parts[1].replace("apples", ""))
    elif parts[1].endswith("oranges"):
        oranges = int(parts[1].replace("oranges", ""))
    elif parts[1].endswith("orange"):
        oranges = int(parts[1].replace("orange", ""))
    
    # Calculate mangoes
    mangoes = n - apples - oranges
    
    return mangoes
