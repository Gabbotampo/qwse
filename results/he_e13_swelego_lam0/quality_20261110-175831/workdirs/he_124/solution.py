import re

def valid_date(date):
    """You have to write a function which validates a given date string and
    returns True if the date is valid otherwise False.
    The date is valid if all of the following rules are satisfied:
    1. The date string is not empty.
    2. The number of days is not less than 1 or higher than 31 days for months 1,3,5,7,8,10,12. And the number of days is not less than 1 or higher than 30 days for months 4,6,9,11. And, the number of days is not less than 1 or higher than 29 for the month 2.
    3. The months should not be less than 1 or higher than 12.
    4. The date should be in the format: mm-dd-yyyy
    """
    if not date:
        return False
    if not re.match(r'^\d{2}-\d{2}-\d{4}$', date):
        return False
    month_str, day_str, year_str = date.split('-')
    month = int(month_str)
    day = int(day_str)
    year = int(year_str)
    
    if month < 1 or month > 12:
        return False
    
    if month in [1, 3, 5, 7, 8, 10, 12]:
        max_day = 31
    elif month in [4, 6, 9, 11]:
        max_day = 30
    else:  # month is 2
        max_day = 29  # assuming non-leap year for simplicity
    
    if day < 1 or day > max_day:
        return False
    
    return True
