def valid_date(date):
    """You have to write a function which validates a given date string and
    returns True if the date is valid otherwise False.
    The date is valid if all of the following rules are satisfied:
    1. The date string is not empty.
    2. The number of days is not less than 1 or higher than 31 days for months 1,3,5,7,8,10,12. And the number of days is not less than 1 or higher than 30 days for months 4,6,9,11. And, the number of days is not less than 1 or higher than 29 for the month 2.
    3. The months should not be less than 1 or higher than 12.
    4. The date should be in the format: mm-dd-yyyy

    for example: 
    valid_date('03-11-2000') => True

    valid_date('15-01-2012') => False

    valid_date('04-0-2040') => False

    valid_date('06-04-2020') => True

    valid_date('06/04/2020') => False
    """
    if not date or not isinstance(date, str):
        return False
    
    # Check format: mm-dd-yyyy
    parts = date.split('-')
    if len(parts) != 3:
        return False
    
    mm_str, dd_str, yyyy_str = parts
    
    # Check that each part is a valid number string (no extra characters)
    # Also ensure they are properly formatted (e.g., no leading/trailing spaces)
    if not mm_str or not dd_str or not yyyy_str:
        return False
    
    # Check that each part is a valid integer string
    try:
        month = int(mm_str)
        day = int(dd_str)
        year = int(yyyy_str)
    except ValueError:
        return False
    
    # Check that the string representation matches (no leading zeros issues, but 01 is fine)
    # We need to ensure the format is strictly mm-dd-yyyy where mm, dd, yyyy are numeric
    # The split by '-' already ensures the delimiter is correct
    
    # Check month range
    if month < 1 or month > 12:
        return False
    
    # Check day range based on month
    if month in [1, 3, 5, 7, 8, 10, 12]:
        if day < 1 or day > 31:
            return False
    elif month in [4, 6, 9, 11]:
        if day < 1 or day > 30:
            return False
    elif month == 2:
        if day < 1 or day > 29:
            return False
    
    # Check year is a valid positive integer (4 digits ideally, but the problem doesn't strictly say 4 digits)
    # The format is yyyy, so let's ensure it's a 4-digit year string
    if len(yyyy_str) != 4:
        return False
    
    # Additional check: ensure the original string parts don't have extra dashes or other issues
    # Reconstruct and compare to ensure no extra characters
    reconstructed = f"{mm_str}-{dd_str}-{yyyy_str}"
    if reconstructed != date:
        return False
    
    return True
