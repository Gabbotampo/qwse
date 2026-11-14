def Strongest_Extension(class_name, extensions):
    import math

    def extension_strength(extension):
        cap = sum(1 for c in extension if c.isupper())
        sm = sum(1 for c in extension if c.islower())
        return cap - sm

    strongest = extensions[0]
    max_strength = extension_strength(strongest)

    for ext in extensions[1:]:
        strength = extension_strength(ext)
        if strength > max_strength:
            max_strength = strength
            strongest = ext
        elif strength == max_strength:
            if extensions.index(ext) < extensions.index(strongest):
                strongest = ext

    return f"{class_name}.{strongest}"
