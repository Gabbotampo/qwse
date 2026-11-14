from typing import List

def Strongest_Extension(class_name: str, extensions: List[str]) -> str:
    def calculate_strength(extension: str) -> float:
        cap = sum(1 for c in extension if c.isupper())
        sm = sum(1 for c in extension if c.islower())
        return cap - sm

    strongest_extension = extensions[0]
    max_strength = calculate_strength(strongest_extension)

    for extension in extensions[1:]:
        strength = calculate_strength(extension)
        if strength > max_strength or (strength == max_strength and extension == strongest_extension):
            strongest_extension = extension
            max_strength = strength

    return f"{class_name}.{strongest_extension}"
