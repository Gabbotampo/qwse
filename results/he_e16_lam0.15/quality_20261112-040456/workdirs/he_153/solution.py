from typing import List

def Strongest_Extension(class_name: str, extensions: List[str]) -> str:
    max_strength = float('-inf')
    strongest_extension = ""
    for ext in extensions:
        cap = sum(1 for c in ext if c.isupper())
        sm = sum(1 for c in ext if c.islower())
        strength = cap - sm
        if strength > max_strength:
            max_strength = strength
            strongest_extension = ext
    return f"{class_name}.{strongest_extension}"
