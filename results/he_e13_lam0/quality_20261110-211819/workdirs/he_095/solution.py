from typing import Dict

def check_dict_case(d: Dict) -> bool:
    """
    Given a dictionary, return True if all keys are strings in lower 
    case or all keys are strings in upper case, else return False.
    The function should return False if the given dictionary is empty.
    """
    if not d:
        return False
    
    keys = d.keys()
    lower_keys = [key for key in keys if isinstance(key, str) and key.islower()]
    upper_keys = [key for key in keys if isinstance(key, str) and key.isupper()]
    
    return len(lower_keys) == len(keys) or len(upper_keys) == len(keys)
