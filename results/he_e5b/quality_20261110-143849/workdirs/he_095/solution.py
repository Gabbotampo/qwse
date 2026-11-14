from typing import Dict

def check_dict_case(dict: Dict) -> bool:
    if not dict:
        return False
    
    lower_keys = set()
    upper_keys = set()
    mixed_keys = set()
    
    for key in dict.keys():
        if not isinstance(key, str):
            return False
        if key.islower():
            lower_keys.add(key)
        elif key.isupper():
            upper_keys.add(key)
        else:
            mixed_keys.add(key)
    
    if lower_keys and not upper_keys and not mixed_keys:
        return True
    if upper_keys and not lower_keys and not mixed_keys:
        return True
    return False
