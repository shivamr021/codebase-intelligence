"""Sample picker: 10 input-length bands, 2 whole questions per band, seeded, with swap on missing pairs."""
from sample import pick_sample

# 40 questions q00..q39; length = 10 * index, so band k (4 questions each, shortest first) is q(4k)..q(4k+3).
LENGTHS = {f"q{i:02d}": 10 * i for i in range(40)}
BANDS = [["q00", "q01", "q02", "q03"], ["q04", "q05", "q06", "q07"], ["q08", "q09", "q10", "q11"],
         ["q12", "q13", "q14", "q15"], ["q16", "q17", "q18", "q19"], ["q20", "q21", "q22", "q23"],
         ["q24", "q25", "q26", "q27"], ["q28", "q29", "q30", "q31"], ["q32", "q33", "q34", "q35"],
         ["q36", "q37", "q38", "q39"]]


def test_two_questions_from_each_of_ten_length_bands():
    """Catches: a picker that draws 20 questions at random over all lengths, so some band gets 0 and another 4."""
    got = pick_sample(LENGTHS, seed=20261121).questions
    assert len(got) == 20
    assert [len([q for q in got if q in band]) for band in BANDS] == [2] * 10


def test_question_missing_from_a_reference_cache_is_swapped_for_the_next_seeded_one():
    """Catches: a picker that keeps a question whose pairs a reference cache lacks (no swap), or drops it without a replacement."""
    first = pick_sample(LENGTHS, seed=20261121).questions
    victim = first[0]  # band 0's first pick
    got = pick_sample(LENGTHS, seed=20261121, usable=lambda q: q != victim)
    band0 = [q for q in got.questions if q in BANDS[0]]
    assert victim not in got.questions
    assert len(band0) == 2 and len(got.questions) == 20
    assert got.swaps == [victim]
    assert set(band0) - set(first) <= set(BANDS[0])  # the replacement is another band-0 question
    assert first[1] in band0  # the other pick stays
