def check_dict_case(d):
    """
    Given a dictionary, return True if all keys are strings in lower 
    case or all keys are strings in upper case, else return False.
    The function should return False is the given dictionary is empty.
    """
    if not d:
        return False
    keys = d.keys()
    lower = all(key.islower() for key in keys)
    upper = all(key.isupper() for key in keys)
    return lower or upper
