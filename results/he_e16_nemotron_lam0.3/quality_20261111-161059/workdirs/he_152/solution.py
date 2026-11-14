
def compare(game, guess):
    return [abs(g - game[i]) if g != game[i] else 0 for i, g in enumerate(guess)]
