def compare(game, guess):
    return [abs(g - dg) if g != dg else 0 for g, dg in zip(game, guess)]
