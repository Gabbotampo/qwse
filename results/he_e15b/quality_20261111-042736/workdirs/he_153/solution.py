from typing import List

def Strongest_Extension(class_name: str, extensions: List[str]) -> str:
    def extension_strength(extension: str) -> float:
        cap = sum(1 for c in extension if c.isupper())
        sm = sum(1 for c in extension if c.islower())
        return cap - sm
    
    strongest = extensions[0]
    max_strength = extension_strength(strongest)
    
    for ext in extensions[1:]:
        strength = extension_strength(ext)
        if strength > max_strength or (strength == max_strength and ext < strongest):
            strongest = ext
            max_strength = strength
    
    return f"{class_name}.{strongest}"
