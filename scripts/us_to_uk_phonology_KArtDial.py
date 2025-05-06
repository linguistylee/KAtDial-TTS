import re

"""
us_to_uk_phonology_KArtDial.py
--------------------------------------
Rule-based American English (SAE) to British English (SBE) IPA converter
for KArtDial-TTS (Knowledge-driven Articulatory Dialectal Text-to-Speech),
developed by USC SAIL.

Author: Cynthia Yoonjeong Lee
Contact: yoonjeol@usc.edu
Date: 2025-04-29

--------------------------------------
Description:
This script applies a series of regex-based phonological transformation rules
to convert Standard American English (SAE) IPA transcriptions into Standard British English (SBE) IPA,
designed for use in KArtDial-TTS dialect-aware synthesis pipelines.

It includes mappings from Misaki (internal phoneme set) to eSpeak-compatible IPA:
    ps = ps.replace('ʤ', 'dʒ').replace('ʧ', 'tʃ')
    ps = ps.replace('A', 'eɪ').replace('I', 'aɪ').replace('Y', 'ɔɪ')
    ps = ps.replace('O', 'oʊ').replace('Q', 'əʊ').replace('W', 'aʊ')
    return ps.replace('ᵊ', 'ə')

--------------------------------------
Key Features:
- Flapping corrections for alveolar taps ([ɾ])
- Rhoticity control with segment-preserving replacements
- Prosodically conditioned /ɹ/ insertion (linking and intrusive /ɹ/)
- Vowel system adjustments (e.g., BATH–TRAP split, COT–CAUGHT merger distinctions)
- Yod coalescence
- HAPPY tensing adjustments
- Lexical exceptions for irregular mappings
- Glottalization rules for certain T-closures
- MARY–MARRY–MERRY split modeling

All transformations preserve the phoneme count unless explicitly noted.

--------------------------------------
Confidentiality Notice:
This implementation is part of the internal KArtDial development at USC SAIL.
Redistribution or external use requires explicit permission from the author.
"""

def convert_us_to_uk(text):
    for _, pattern, replacement in TRANSFORMATION_RULES:
        text = re.sub(pattern, replacement, text)
    return text

# ============================
# Phonological Transformation Rules
# ============================
TRANSFORMATION_RULES = [

    # -------------------------
    # Flapping Rules (Reversal-aware)
    # -------------------------
    # Recovers [ɾ] ([T] in Misaki format) to [d] between vowels, [t] elsewhere
    ("flap_t_unvoiced", r"T", "t"), # Fallback: default flap to [t]

    # -------------------
    # Rhoticity Rules
    # -------------------
    # Step 1: Preserve onset or internal /ɹ/ before r-dropping
    # These protect tokens are restored after r-dropping is applied.

    # 1a. Preserve onset /ɹ/ after [ɚ] when followed by a vowel (e.g., referee /ɚɹˈiː/ → /əɹˈiː/)
    ("exception_ɚɹ_context", r"ɚɹ(?=ˈ?[aeiouəɑɛɪʊ])", "əɹ"),

    # 1b. Preserve onset /əɹ/ when followed by a stressed syllable (e.g., arrest /əɹˈɛst/)
    ("preserve_onset_əɹ", r"əɹ(?=[ˈˌ][aeiouəɑɛɪʊ])", "§§"),
    
    # 1b.5. Preserve word-initial /əɹ/ for verbs like "arrived", "arranged"
    ("protect_general_non_coda_əɹ", r"əɹ(?=[ˈˌaeiouəɑɛɪʊ])", "¤¤"),

    # 1c. Preserve intervocalic /əɹ/ within polysyllabic words (e.g., favorite /fˈeɪvəɹɪt/)
    ("protect_intervocalic_əɹ", r"(?<=[aeiouəɑɛɪʊ])əɹ(?=[aeiouəɑɛɪʊ])", "¤¤"),
    ("protect_ɜɹ_non_coda", r"ɜɹ(?=[ˈˌaeiouəɑɛɪʊ])", "‡‡"),

    # Step 2: Rhotic vowel substitutions
    # Convert syllabic rhotics to non-rhotic British equivalents
    ("exception_ɝ", r"ɝ", "ɜ"),
    ("exception_ɚ", r"ɚ", "ə"),

    # Step 3: Targeted coda rhotic vowel simplification
    # These apply only to tightly scoped rhotic environments
    #  - [ɜɹ] → [ɜə]  (e.g., curtain /kˈɜɹtən/ → /kˈɜətən/)
    #  - [əɹ] → [əə]  (e.g., teacher /tˈitʃəɹ/ → /tˈitʃəə/)
    ("drop_ɜɹ", r"ɜɹ", "ɜə"),
    ("drop_əɹ", r"əɹ(?=\b|[^aeiouæɑʌɛɪɔ][ː]?)", "əə"),
    
    # Step 4: Restore protected /ɹ/ sequences from Step 1
    ("restore_onset_əɹ", r"§§", "əɹ"),
    ("restore_intervocalic_əɹ", r"¤¤", "əɹ"),
    ("restore_protected_ɜɹ", r"‡‡", "ɜɹ"),

    # Step 5: Linking /ɹ/ preservation
    # Minimal version: preserve final /ɹ/ between vowels across word boundaries (e.g., care of not /kɛə əv/ but /kɛəɹəv/)
    ("linking_r_minimal", r"(?<=ə) (?=əv)", "ɹ"),

    # Step 6: General r-dropping (coda /ɹ/)
    # This handles any residual /ɹ/ that survives above rules and isn't linking

    # 6a. Protect long /əːɹ/ before general drop (e.g., murderer /ˈmɜɹdɚɚ/ → /m'ɜdəɹə/)
    ("preserve_long_r", r"əː?ɹ", "##"),

    # 6b. Drop coda /ɹ/: must follow a vowel and not be followed by another vowel
    ("r_dropping_general", r"([aeiouæɑʌɛɪɔː])ɹ(?![aeiouɪʊəɔː])", r"\1ə"),      
    
    # 6c. Restore protected long /əːɹ/
    ("restore_long_r", r"##", "əɹ"),

    # -------------------------
    # Vowel Shift Rules
    # -------------------------
    #  - cot:          [ɑ] → [ɒ]     (cot /kɑt/ → /kɒt/)
    #  - bath_trap:    [æ] → [ɑ]     (bath /bæθ/ → /bɑθ/)
    #  - trap_general: [æ] → [a]     (trap /træp/ → /trap/)
    ("cot",          r"ɑ",                   "ɒ"),   # COT–CAUGHT distinction
    ("bath_trap",    r"æ(?=[fs]|\w*n[td])",  "ɑ"),   # BATH lexical set
    ("trap_general", r"æ",                   "a"),   # general trap vowel
    #  - go:          [oʊ] → [əʊ]     (go /goʊ/ → /gəʊ/)
    ("goat",  r"O",  "Q"),    # GOAT diphthong O → Q

    # -------------------------
    # Yod Coalescence
    # -------------------------
    # Applies in stressed onsets before consonants and handles optional stress marker (excludes "to", "do", "two")
    # Implements coalescence (e.g., tune → /ʧun/, duty → /ʤuti/)
    #  - yod_t: /tu/ → /ʧu/  (e.g., tune /tun/ → /ʧun/)
    #  - yod_d: /du/ → /ʤu/  (e.g., duke /duk/ → /ʤuk/)
    # Yod Coalescence (coalesce if t + optional stress + u + consonant, not vowel) 
    # ("yod_t", r"tˈu(?=[^aeiouəɪʊ])", "ʧˈu"),
    # ("yod_d", r"dˈu(?=[^aeiouəɪʊ])", "ʤˈu"),
    ("yod_t", r"(?<!\b)tˈu(?=[^aeiouəɪʊ])", "ʧˈu"),
    ("yod_d", r"(?<!\b)dˈu(?=[^aeiouəɪʊ])", "ʤˈu"),
    
    # -------------------------
    # HAPPY Tensing
    # -------------------------
    # Substitute unstressed word final /i/ → /ɪ/  (happy /hˈæpi/ → /hˈapɪ/)
    ("happy_tensing",  r"(?<=[^ˈˌ])i\b", "ɪ"),

    # -------------------------
    # Glottalization
    # -------------------------
    # Undoes glottalization /ʔn̩/ → /tn̩/  (button /bˈʌʔn̩/ → /bˈʌtn̩/)
    ("undo_glottalization", r"ʔ(?=(?:ᵊn|n̩|n)\b)", "t"), 
    
    # -------------------------
    # Lexical Exceptions
    # -------------------------
    ("lexical_tissue",    r"tˈɪʃu",      "tˈɪsu"),       # tissue
    ("lexical_schedule",  r"skˈɛʤul",  "sjˈɛʤul"),   # schedule
    ("lexical_leisure",   r"lˈiʒɚ",    "lˈɛʒə"),     # leisure
    ("lexical_sure",      r"ʃˈʊɹ",      "ʃˈʊə"),      # sure

    # MARY–MARRY–MERRY Split
    ("mary_mary",    r"mˈɛɹi",    "mˈeɹi"),       # Mary
    ("mary_fairy",   r"fˈɛɹi",    "fˈeɹi"),       # fairy
    ("mary_dairy",   r"dˈɛɹi",    "dˈeɹi"),       # dairy
    ("mary_wary",    r"wˈɛɹi",    "wˈeɹi"),       # wary
    ("mary_canary",  r"kənˈɛɹi",  "kˈəneɹi")      # canary
]
