import re

"""
us_to_sp_phonology_KAtDial.py
--------------------------------------
Rule-based American English (SAE) to for Spanish-influenced English (SPA) IPA converter
for KAtDial-TTS (Knowledge-driven Attribute Dialectal Text-to-Speech),
developed by USC SAIL.

Author: Cynthia Yoonjeong Lee
Contact: yoonjeol@usc.edu
Date: 2025-05-19

--------------------------------------
Description:
This script applies a series of regex-based phonological transformation rules
to convert Standard American English (SAE) IPA transcriptions into Spanish-accented English (SPA) IPA,
designed for use in KAtDial-TTS dialect-aware synthesis pipelines.

It includes mappings from Misaki (internal phoneme set) to eSpeak-compatible IPA:
    ps = ps.replace('ʤ', 'dʒ').replace('ʧ', 'tʃ')
    ps = ps.replace('A', 'eɪ').replace('I', 'aɪ').replace('Y', 'ɔɪ')
    ps = ps.replace('O', 'oʊ').replace('Q', 'əʊ').replace('W', 'aʊ')
    return ps.replace('ᵊ', 'ə')

--------------------------------------
Key Features:
# - Stop reduction (word-initial /p, t, k/ → /b, d, ɡ/)
# - Consonant substitutions at word-initial or primary-stressed onsets: /v/→/b/, /θ/→/s/, /ð/→/d/, /ʃ/→/ʧ/, /z/→/s/, /ʤ/→/j/
# - Spanish rhoticity: /ɹ/ → trill [r] word-initially and after [l, n, s]; flap [ɾ] elsewhere
# - Vowel epenthesis (cluster repair): consumes the preceding space (" sp"→"esp", " st"→"est", " sk"→"esk")
# - Final consonant devoicing (word-final /b, d, ɡ, z, ʤ/ → /p, t, k, s, ʧ/)
# - Vowel simplifications (lax → tense): /ɪ/→/i/, /ʊ/→/u/, /æ/→/a/, /ʌ/→/a/, /ɛ/→/e/, /ɜ/→/e/
# - Environment-specific /ɔ/→/o/ before [l or ɹ]; /ɔ/→/a/ elsewhere (skip before ŋ)
# - Monophthongization: /eɪ/→/e/, /oʊ/→/o/
# - Schwa simplification: /ᵊ/ → /a/

--------------------------------------
Confidentiality Notice:
This implementation is part of the internal KAtDial development at USC SAIL.
Redistribution or external use requires explicit permission from the author.
"""

def convert_us_to_sp(text):
    for _, pattern, replacement in TRANSFORMATION_RULES:
        text = re.sub(pattern, replacement, text)
    return text

# ==================================================
# US-to-Spanish-Influenced English Conversion Rules
# Using Misaki Phoneme Set
# ==================================================

TRANSFORMATION_RULES = [

    # -------------------------
    # Stop Reduction (word-initial unaspirated hack)
    # -------------------------
    # Spanish L1 speakers don’t aspirate word-initial /p t k/, using voiced stops instead.
    # Misaki doesn’t have separate “unaspirated” voiceless symbols,
    # so remapping /p/→/b/, /t/→/d/, /k/→/ɡ/ at word start is a practical hack.
    # ("stop_p_to_b_word_initial", r"\bp", "b"),  # /p/ → /b/
    # ("stop_t_to_d_word_initial", r"\bt", "d"),  # /t/ → /d/
    # ("stop_k_to_g_word_initial", r"\bk", "ɡ"),  # /k/ → /ɡ/

    # -------------------------
    # Consonant Substitutions only at word-initial or primary-stressed syllable onsets
    # -------------------------
    # /v/ → /b/ (very → bery)
    ("v_to_b",      r"\bv",    "b"),
    # /θ/ → /s/ (think → /sink)
    ("θ_to_s",  r"\bθ",    "s"),
    # /ð/ → /d/ (this → dis)
    ("ð_to_d",    r"\bð",    "d"),
    # /ʃ/ (Misaki 'ʧ') → /ʧ/ (she → che)
    # ("ʃ_to_ch",   r"\bʃ",    "ʧ"),
    # /z/ → /s/ (zebra → sebra)
    ("z_to_s",      r"\bz",    "s"),
    # /dʒ/ (Misaki 'ʤ') → /j/ (judge → yudge)
    ("ʤ_to_j",    r"\bʤ",    "j"),

    # -------------------------
    # Spanish Rhoticity Rules
    # -------------------------
    # Map English approximant /ɹ/ → flap [ɾ] (Misaki 'T') or trill [r]
    #("r_to_trill", r"ɹ",            "r"),
    #("flap_to_trill",   r"T",            "r"),
    # Coronal stops /d/ and /t/ in coda position map to trill [r]
    # ("coda_dt_to_r", r"(?<=[aeiou])[dt](?=\\b)", "r"),
    
    # Word-initial /ɹ/ → trill
    ("r_initial_to_trill", r"\bɹ", "r"),
    # Intervocalic /ɹ/ → tap
    ("r_intervocalic_to_flap", r"(?<=[aeiou])ɹ(?=[aeiou])", "T"),
    # Post-consonantal onset: CɹV → CɾV
    ("r_after_consonant_to_flap", r"(?<=[^aeiou\s])ɹ(?=[aeiou])", "T"),
    # Final /ɹ/ → flap
    ("final_ɹd_to_r", r"ɹd\b", "Td"),
    ("r_final_delete", r"ɹ\b", "T"),  # replace with "ɾ" if modeling less fluent speakers

    # -------------------------
    # Epenthesis (Cluster Repair)
    # -------------------------
    # Preserve overall length by replacing " sp" → "esp", etc.
    # Epenthetic “e” consumes the preceding space.
    ("initial_sp_to_esp", r" sp", "esp"), # Fluent speakers may not need this.
    ("initial_st_to_est", r" st", "est"),
    ("initial_sk_to_esk", r" sk", "esk"),
    # Could also add " sm" → "esm", " sn" → "esn", etc. if needed.
    ("initial_sm_to_esm", r" sm", "esm"),
    ("initial_sn_to_esn", r" sn", "esn"),
    ("initial_sl_to_esl", r" sl", "esl"),  # "sl" → "esl" (e.g., "sleeve" → "esleev"),

    # -------------------------
    # Final Consonant Devoicing
    # -------------------------
    # /b/ → /p/ (cab → cap)
    # /d/ → /t/ (bad → bat)
    # /g/ → /k/ (big → bik)
    # /z/ → /s/ (days → dais)
    # /dʒ/ (Misaki 'ʤ') → /ʧ/ (badge → batch)
    ("final_b_to_p",      r"b\b",  "p"),
    ("final_d_to_t",      r"d\b",  "t"),
    ("final_g_to_k",      r"ɡ\b",  "k"),
    ("final_z_to_s",      r"z\b",  "s"),
    ("final_dzh_to_tch",  r"ʤ\b",  "ʧ"),

    # -------------------------
    # Vowel Simplifications
    # -------------------------
    # Map English lax vowels to tense vowels:
    # /ɪ/→/i/, /ʊ/→/u/, /æ/→/a/, /ʌ/→/a/, /ɛ/→/e/
    ("vowel_ɪ_to_i",      r"ɪ",    "i"),
    ("vowel_ʊ_to_u",      r"ʊ",    "u"),
    ("vowel_æ_to_a",      r"æ",    "a"),
    ("vowel_ɑ_to_a",      r"ɑ",    "a"),
    ("vowel_ʌ_to_a",      r"ʌ",    "a"),
    ("vowel_ɛ_to_e",      r"ɛ",    "e"),
    ("vowel_ɜ_to_a",      r"ɜ",    "e"),    # bird → b/a/rd
    ("ɔ_before_l_or_r_to_o",   r"ɔ(?=[lrɹT])", "o"),  # Environment-specific: ɔ → o before “l” or “r” (call → c/o/ll, also → st/o/r)
    ("vowel_ɔ_to_a",      r"ɔ(?!ŋ)",    "a"),    # caught → c/a/t (skip when followed by ŋ)

    # -------------------------
    # Monophthongization
    # -------------------------
    # /eɪ/ → /e/  (m/eɪ/ → m/e/)
    # /oʊ/ → /o/  (g/oʊ/ → g/o/)
    ("diphthong_eɪ_to_a", r"A", "e"),
    ("diphthong_oʊ_to_o", r"O", "o"),

    # -------------------------
    # Undo Vowel Reduction
    # -------------------------
    # Map schwa symbol 'ᵊ' → 'a'
    ("schwa_to_a",        r"ᵊ",    "a"),
]
