"""A toy next-word model: why the same prompt can produce different text.

This is NOT how a large language model is built. A real model is a neural network that
scores every possible next token using patterns learned from enormous amounts of text.
The toy keeps one idea: text is produced one piece at a time by choosing among likely
continuations, and the choice can be random.
"""

import random
from collections import Counter, defaultdict

CORPUS = """
expenses over the limit require approval .
expenses over the limit require a receipt .
meals over the limit require approval .
receipts are required for expenses over the limit .
expenses under the limit are paid weekly .
"""


def train(text: str) -> dict[str, Counter]:
    """Count which word follows which."""
    follows: dict[str, Counter] = defaultdict(Counter)
    for sentence in text.strip().splitlines():
        words = sentence.split()
        for current, nxt in zip(words, words[1:], strict=False):
            follows[current][nxt] += 1
    return follows


def next_word_probabilities(
    model: dict[str, Counter], word: str, temperature: float
) -> dict:
    """Probability of each next word. Lower temperature favors the likeliest word."""
    counts = model[word]
    if temperature == 0:
        best = max(sorted(counts), key=counts.__getitem__)
        return {w: (1.0 if w == best else 0.0) for w in sorted(counts)}
    weights = {w: counts[w] ** (1 / temperature) for w in sorted(counts)}
    total = sum(weights.values())
    return {w: weights[w] / total for w in weights}


def generate(
    model, first_word: str, temperature: float, seed: int, max_words: int = 10
) -> str:
    rng = random.Random(seed)
    words = [first_word]
    while words[-1] != "." and len(words) < max_words:
        probs = next_word_probabilities(model, words[-1], temperature)
        words.append(rng.choices(list(probs), weights=list(probs.values()))[0])
    return " ".join(words)


if __name__ == "__main__":
    model = train(CORPUS)
    print("Next-word probabilities after 'limit' (temperature 1.0):")
    for word, p in next_word_probabilities(model, "limit", 1.0).items():
        print(f"  {word:<8} {p:.2f}")
    print("\nTemperature 0 (always the most likely word), three runs:")
    for seed in (1, 2, 3):
        print("  ", generate(model, "expenses", temperature=0, seed=seed))
    print("\nTemperature 1.0 (sampled), three runs with different random seeds:")
    for seed in (1, 2, 3):
        print("  ", generate(model, "expenses", temperature=1.0, seed=seed))
