            q = a // b
            r = a - b * q
            if r != 0 and ((a < 0) ^ (b < 0)): # If signs differ, Python's // floors down, so q is too small (more negative).
                # Example: -7 // 3 = -3. Trunc(-7/3) = -2.
                # We want q = -2.
                # Python q = -3. We need to add 1.
                q += 1
                r = a - b * q # -7 - 3*(-2) = -1.
            elif r != 0 and (a > 0 and b < 0):
                 # Example: 7 // -3 = -3. Trunc(7/-3) = -2.
                 # Python q = -3. We want -2.
                 q += 1
                 r = a - b * q
            