"""L1 locale-name derivation. Expectations are hand-written from the ISO 639 / CLDR English names."""
from lt_core import locale_names


def _folder(codes, folder="src/locales", ext="ts"):
    return [f"{folder}/{c}.{ext}" for c in codes]


def test_new_middle_locale_files_get_their_english_name_and_unmapped_codes_are_listed_not_guessed():
    files = _folder(["eo", "km", "fr", "fr-CA", "ckb", "gu", "he", "is", "ja", "ko", "kh"])
    names, unmapped = locale_names(files)
    assert names["src/locales/eo.ts"] == "Esperanto"
    assert names["src/locales/km.ts"] == "Khmer"
    assert names["src/locales/fr-CA.ts"] == "French (Canada)"
    assert names["src/locales/ckb.ts"] == "Central Kurdish"
    assert "src/locales/kh.ts" not in names
    assert unmapped == ["src/locales/kh.ts"]


def test_new_middle_a_folder_of_ordinary_source_files_is_not_a_locale_folder_even_when_two_stems_parse():
    # 'is' and 'no' are valid language codes but 2 of 10 stems is 20% < 80%: no names at all.
    files = _folder(["is", "no", "app", "index", "utils", "core", "parser", "render", "store", "types"], "src/core")
    names, unmapped = locale_names(files)
    assert names == {}
    assert unmapped == []


def test_new_middle_a_folder_with_fewer_than_ten_files_gets_no_names_even_when_every_stem_is_a_language_code():
    # one stray en.ts next to code files, or a 3-file folder: not a locale folder
    assert locale_names(_folder(["en", "fr", "de"], "src/v3/locales")) == ({}, [])
