# textkit

- `textkit.stats.count_words(text)`: number of words (runs of letters, digits, apostrophes or hyphens).
- `textkit.stats.wc(text)`: deprecated alias for `count_words`.
- `textkit.summary.describe(text)`: a one-line description with words, lines and average word length.
- `textkit.batch.word_counts(paths)`: words per file, as a dict.
- `python -m textkit.cli FILE...` prints the word count of each file.
