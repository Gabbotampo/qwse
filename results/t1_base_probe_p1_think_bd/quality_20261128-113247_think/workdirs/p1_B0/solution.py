   def parse_value(s):
       if s.startswith('#'):
           rest = s[1:]
           if rest == '' or (rest[0] in '+-' and len(rest) > 1 and rest[1:].isdigit()) or (rest[0] not in '+-' and rest.isdigit()):
               # Check if it's a valid integer string
               try:
                   return int(rest)
               except ValueError:
                   pass
           # If not int, it's a string. Strip leading \ if present.
           if s.startswith('\\#'):
               s = s[1:]
           return decode_escapes(s)
       elif s.startswith('?'):
           if s == '?on': return True
           if s == '?off': return False
           raise ValueError(f"Unknown ? word: {s}")
       elif s.startswith('@'):
           rest = s[1:]
           if rest == '': return []
           items = split_by_pipe(rest)
           return [decode_escapes(item, in_list=True) for item in items]
       else:
           return decode_escapes(s)
   