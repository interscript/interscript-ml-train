"""Urdu diacritization constants.

Urdu uses an extended Arabic script (Nastaliq) with additional letters
for sounds not in Arabic. Short vowels (harakat) are normally omitted.

Urdu-specific letters (not in standard Arabic):
  - ں (noon ghunna)  - U+06BA
  - ھ (do chashmi he) - U+06BE
  - ڑ (ray) - U+0693
  - ے (bari ye) - U+06D2
  - ژ (zhe) - U+0698 (shared with Persian)
  - گ (gaf) - U+06AF (shared with Persian)
  - پ (pe) - U+067E (shared with Persian)
  - چ (che) - U+0686 (shared with Persian)
  - ک (khe) - U+06A9 (Persian kaf)
  - ی (ye) - U+06CC (Persian yeh)
"""

URDU_LETTERS = set("ابپتثجچحخدذرڑزژسشصضطظعغفقکگلمنںوہھھیےءأإآؤئ")
ALL_LETTERS = URDU_LETTERS

# Harakat — same as Arabic/Persian
FATHA = "َ"
DAMMA = "ُ"
KASRA = "ِ"
SUKUN = "ْ"
SHADDA = "ّ"
FATHATAN = "ً"
DAMMATAN = "ٌ"
KASRATAN = "ٍ"

HARAQAT = {FATHA, DAMMA, KASRA, SUKUN, SHADDA, FATHATAN, DAMMATAN, KASRATAN}

HARAQAT_LIST = [
    "", FATHA, DAMMA, KASRA, SUKUN, SHADDA, FATHATAN, DAMMATAN, KASRATAN,
]
NUM_HARAQAT = len(HARAQAT_LIST)

TATWEEL = "ـ"
STRIP_CHARS = set("‌‍‎‏") | {TATWEEL}
PAD_ID = 0
