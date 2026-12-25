import pytest
from kale_numbers import TABLE

from sanstok.sandhi import cardinal, number_value, ordinal


@pytest.mark.parametrize("line", TABLE)
def test_one_to_hundred(line):
    n, names, orders = line.split()
    wanted, order = names.split("/"), orders.split("/")
    got = [x.stem for x in cardinal(int(n))]
    assert got[0] == wanted[0]
    assert set(wanted) <= set(got)
    ordinals = [x.stem for x in ordinal(int(n))]
    assert ordinals[0] == order[0]
    assert set(order) <= set(ordinals)


# Notes 08, A1, "Building numbers above 100": Whitney 478, Kale 161, Lilavati v. 21.
@pytest.mark.parametrize(("n", "stem"), [
    (101, "ekADikaSata"), (105, "paYcADikaSata"), (112, "dvAdaSADikaSata"), (150, "paYcASadaDikaSata"),
    (754, "catuHpaYcASaduttarasaptaSata"), (200, "dviSata"), (300, "triSata"), (800, "azwaSata"), (2000, "dvisahasra"), (8000, "azwasahasra"),
])
def test_above_hundred(n, stem):
    assert stem in [x.stem for x in cardinal(n)]


# The same place, "Errors and disagreements": wrong names that circulate.
@pytest.mark.parametrize("wrong", ["triviMSati", "zaqRavati", "dvASIti"])
def test_wrong_names_are_not_made(wrong):
    assert all(wrong != x.stem for n in range(1, 101) for x in cardinal(n))
    assert number_value(wrong) is None


def test_genders():
    """Notes 08, A2: 1-19 agree with the noun, 20-99 are feminine nouns, 100 and up neuter except koti (f.)."""
    assert cardinal(5)[0].genders == ("m", "f", "n")
    assert cardinal(20)[0].genders == cardinal(99)[0].genders == ("f",)
    assert cardinal(100)[0].genders == cardinal(1000)[0].genders == ("n",)
    assert cardinal(10**7)[0].genders == ("f",)


def test_feminine_ordinals():
    """Notes 08, A3, table of ordinals 1-10, and "Feminines are in -I, except 1st, 2nd and 3rd"."""
    wanted = "praTamA dvitIyA tftIyA caturTI paYcamI zazWI saptamI azwamI navamI daSamI ekAdaSI".split()
    assert [ordinal(n)[0].feminine for n in range(1, 12)] == wanted


def test_every_name_reads_back():
    numbers = [*range(0, 1300), 1892, 1947, 2000, 2025, 9999, 10005, 10800, 99999, 123456, 10**6, 10**7, 12345678, 105 * 10**7, 10**9 + 5, 10**12, 10**14 - 1]
    names: dict[str, int] = {}
    for n in numbers:
        for x in cardinal(n):
            assert number_value(x.stem) == n, x.stem
            assert names.setdefault(x.stem, n) == n, f"{x.stem} names two numbers"


@pytest.mark.parametrize(("word", "value"), [
    ("ekaH", 1), ("dve", 2), ("trIRi", 3), ("catasraH", 4), ("zaw", 6), ("azwO", 8), ("viMSatiH", 20), ("triMSat", 30), ("Satam", 100),
    ("paYcADikaM Satam", 105), ("paYcottaram ayutam", None), ("108", 108), ("SUnyam", 0), ("rAma", None), ("ekaSata", None), ("", None),
])
def test_reading(word, value):
    assert number_value(word) == value


def test_out_of_range():
    for call in (lambda: cardinal(-1), lambda: cardinal(10**14), lambda: ordinal(0)):
        with pytest.raises(ValueError):
            call()


def test_no_tama_before_twenty():
    """5.2.56 gives -tama only from viMSati on. zoqaSantama was once offered beside zoqaSa."""
    assert [[x.stem for x in ordinal(n)] for n in range(11, 20)] == [
        ["ekAdaSa"], ["dvAdaSa"], ["trayodaSa"], ["caturdaSa"], ["paYcadaSa"], ["zoqaSa"], ["saptadaSa"], ["azwAdaSa"],
        [x.stem for x in ordinal(19)]]
    assert not any(x.stem.endswith("Santama") for n in range(11, 20) for x in ordinal(n))
