def check_dict_case(dict):
    """
    Given a dictionary, return True if all keys are strings in lower 
    case or all keys are strings in upper case, else return False.
    The function should return False is the given dictionary is empty.
    """
    if not dict:
        return False

    keys = list(dict.keys())
    all_lower = all(isinstance(k, str) and k == k.lower() for k in keys)
    all_upper = all(isinstance(k, str) and k == k.upper() for k in keys)

    return all_lower or all_upper
