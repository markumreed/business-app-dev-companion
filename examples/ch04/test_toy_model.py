from toy_model import CORPUS, generate, next_word_probabilities, train

MODEL = train(CORPUS)


def test_probabilities_sum_to_one() -> None:
    assert abs(sum(next_word_probabilities(MODEL, "limit", 1.0).values()) - 1) < 1e-9


def test_temperature_zero_is_repeatable_whatever_the_seed() -> None:
    runs = {generate(MODEL, "expenses", temperature=0, seed=s) for s in range(20)}
    assert len(runs) == 1


def test_sampling_varies_across_seeds_but_repeats_with_the_same_seed() -> None:
    runs = {generate(MODEL, "expenses", temperature=1.0, seed=s) for s in range(20)}
    assert len(runs) > 1
    assert generate(MODEL, "expenses", 1.0, seed=7) == generate(
        MODEL, "expenses", 1.0, seed=7
    )


def test_lower_temperature_concentrates_probability() -> None:
    hot = next_word_probabilities(MODEL, "limit", 2.0)
    cool = next_word_probabilities(MODEL, "limit", 0.5)
    assert max(cool.values()) > max(hot.values())
