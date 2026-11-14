import re

def fix_spaces(text):
    text = text.replace(' ', '_')
    text = re.sub(r'_{3,}', '-', text)
    return text
