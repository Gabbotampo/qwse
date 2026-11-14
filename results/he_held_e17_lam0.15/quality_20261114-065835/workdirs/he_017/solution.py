from typing import List


def parse_music(music_string: str) -> List[int]:
    """ Input to this function is a string representing musical notes in a special ASCII format.
    Your task is to parse this string and return list of integers corresponding to how many beats does each
    note last.

    Here is a legend:
    'o' - whole note, lasts four beats
    'o|' - half note, lasts two beats
    '.|' - quater note, lasts one beat

    >>> parse_music('o o| .| o| o| .| .| .| .| o o')
    [4, 2, 1, 2, 2, 1, 1, 1, 1, 4, 4]
    """
    note_values = {'o': 4, 'o|': 2, '.|': 1}
    result = []
    i = 0
    while i < len(music_string):
        if i + 1 < len(music_string) and music_string[i] == 'o' and music_string[i + 1] == '|':
            result.append(note_values['o|'])
            i += 2
        elif i + 1 < len(music_string) and music_string[i] == '.' and music_string[i + 1] == '|':
            result.append(note_values['.|'])
            i += 2
        elif music_string[i] == 'o':
            result.append(note_values['o'])
            i += 1
        else:
            i += 1
    return result
