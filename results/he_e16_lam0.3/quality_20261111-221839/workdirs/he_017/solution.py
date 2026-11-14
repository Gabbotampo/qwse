from typing import List


def parse_music(music_string: str) -> List[int]:
    """ Input to this function is a string representing musical notes in a special ASCII format.
    Your task is to parse this string and return list of integers corresponding to how many beats does each
    note last.

    Here is a legend:
    'o' - whole note, lasts four beats
    'o|' - half note, lasts two beats
    '.|' - quater note, lasts one beat
    """
    notes = music_string.split()
    beat_values = []
    for note in notes:
        if note == 'o':
            beat_values.append(4)
        elif note == 'o|':
            beat_values.append(2)
        elif note == '.|':
            beat_values.append(1)
    return beat_values
