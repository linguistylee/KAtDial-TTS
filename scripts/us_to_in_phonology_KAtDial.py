import re

"""
us_to_in_phonology_KAtDial.py
--------------------------------------
Rule-based American English (SAE) to General Indian English (GIE) IPA converter
for KAtDial-TTS (Knowledge-driven Attribute Dialectal Text-to-Speech),
developed by USC SAIL.

Author: Cynthia Yoonjeong Lee
Contact: yoonjeol@usc.edu
Date: 2026-01-12

--------------------------------------
Description:
This script applies a series of regex-based phonological transformation rules
to convert Standard American English (SAE) IPA transcriptions into General Indian 
English (GIE) IPA, designed for use in KAtDial-TTS dialect-aware synthesis pipelines.

It includes mappings from Misaki (internal phoneme set) to eSpeak-compatible IPA:
    ps = ps.replace('ʤ', 'dʒ').replace('ʧ', 'tʃ')
    ps = ps.replace('A', 'eɪ').replace('I', 'aɪ').replace('Y', 'ɔɪ')
    ps = ps.replace('O', 'oʊ').replace('Q', 'əʊ').replace('W', 'aʊ')
    return ps.replace('ᵊ', 'ə')

--------------------------------------
Key Features (GIE Mapping):
# - Unaspiration of voiceless stops: /pʰ, tʰ, kʰ/ → /p, t, k/ (Handled by embeddings)
# - Dentalization of fricatives: /θ/ → /t̪/, /ð/ → /d̪/
# - Retroflexion of /t, d/ → /ʈ, ɖ/
# - GIE Rhoticity: /ɹ/ → /T/ (Misaki flap)
# - Clear L realization: /ɫ/ → /l/
# - /v/ → /w/ merger
# - /f/ → /p/ (Aspiration handled by speaker embedding)
# - /ʒ/ → /z/ 
# - Vowel shifts: /ɪ/→/i/, /ʊ/→/u/, /æ, ɑ/→/a/, /ɛ, ɜ/→/e/
# - Neutralization: /ʌ/ → /ə/
# - Consistent Rounding: /ɔ/ → /o/
# - Monophthongization: /eɪ/ (Misaki A) → /e/, /oʊ/ (Misaki O) → /o/
# - Schwa simplification: /ə/ → /a/
# - Syllabic sonorants: /l̩/ → /əl/, /n̩/ → /ən/, /m̩/ → /əm/

--------------------------------------
Confidentiality Notice:
This implementation is part of the internal KAtDial development at USC SAIL.
Redistribution or external use requires explicit permission from the author.
"""

def convert_us_to_in(text):
    for _, pattern, replacement in TRANSFORMATION_RULES:
        text = re.sub(pattern, replacement, text)
    return text

# ==================================================
# US-to-Indian English Conversion Rules
# Using Misaki Phoneme Set
# ==================================================

TRANSFORMATION_RULES = [

    # ------------------------------------
    # Unaspiration of Voiceless Stops
    # ------------------------------------
    # ("unaspirated_p", r"\bp", "b"),
    # ("unaspirated_t", r"\bt", "d"),
    # ("unaspirated_k", r"\bk", "g"),
    # (Left commented: Speaker embeddings handle p, t, k)  

    # ------------------------------------
    # Retroflexion of Stops and R
    # ------------------------------------
    ("t_to_ʈ", r"t", "ʈ"),
    ("d_to_ɖ", r"d", "ɖ"),
    # GIE Update: Using Misaki Flap 'T' instead of retroflex flap 'ɽ'
    ("ɹ_to_T", r"ɹ", "T"),
    
    ## Legacy/Hindi specific mappings preserved for reference:
    ## ("d_to_ɖ", r"d", "T"),
    ## ("ɹ_to_ɾ", r"ɹ", "r"),
    ## ("ɹ_initial_to_ɽ", r"\bɹ", "T"),
    ## ("ɹ_after_lns_to_ɽ", r"(?<=[lns])ɹ", "T"),
    # ("ɹ_initial_to_ɽ", r"\bɹ", "ɽ"),
    # ("ɹ_after_lns_to_ɽ", r"(?<=[lns])ɹ", "ɽ"),
    # ("ɹ_intervocalic_to_flap", r"(?<=[aeiou])ɹ(?=[aeiou])", "ɽ"),
    # ("ɹ_elsewhere_to_ɾ", r"ɹ", "ɽ"),

    # ------------------------------------
    # Dentalization of Fricatives
    # ------------------------------------
    ("θ_to_t_dental", r"θ", "t̪"),
    ("ð_to_d_dental", r"ð", "d̪"),
    # ("θ_to_t_dental", r"θ", "t"),
    # ("ð_to_d_dental", r"ð", "d"),
    ("dark_l_to_l", r"ɫ", "l"),        # GIE uses clear L

    # ------------------------------------
    # Consonant Substitutions
    # ------------------------------------
    ("v_to_w", r"v", "w"),
    # ("f_to_ph", r"f", "p"),            # Embedding handles p-aspiration
    ("ʒ_to_z", r"ʒ", "z"),
    # ("ŋ_final_to_ŋɡ", r"ŋ\b", "ŋɡ"), # Embedding handles nasal/stop nuance

    # ------------------------------------
    # Cluster Repair: /sC/ → /ʃC/
    # ------------------------------------
    # ("s_cluster_to_ʃ", r"\bs(?=[pʈk])", "ʃ"),
    # Removed: Regional marker not prevalent in GIE

    # ------------------------------------
    # Vowel Simplifications
    # ------------------------------------
    ("ɪ_to_i", r"ɪ", "i"),
    ("ʊ_to_u", r"ʊ", "u"),
    ("æ_to_a", r"æ", "a"),
    ("ʌ_to_ə", r"ʌ", "ə"),             # Shifted to schwa for GIE neutrality
    ("ɑ_to_a", r"ɑ", "a"),
    ("ɛ_to_e", r"ɛ", "e"),
    ("ɜ_to_e", r"ɜ", "e"),
    ("ɔ_to_o", r"ɔ", "o"),             # General Rounding for GIE
    
    # ------------------------------------
    # Monophthongization and Schwa
    # ------------------------------------
    ("eɪ_to_e", r"A", "e"),
    ("oʊ_to_o", r"O", "o"),
    ("ə_to_a", r"ᵊ", "a"),

    # ------------------------------------
    # Syllabic Sonorants (Opening the 'swallowed' sounds)
    # ------------------------------------
    ("l_syllabic_to_al", r"l̩", "əl"),
    ("n_syllabic_to_an", r"n̩", "ən"),
    ("m_syllabic_to_am", r"m̩", "əm"),

    # -------------------------
    # Lexical Exceptions (Strict 1:1 Alignment)
    # -------------------------
    ("lexical_zebra",      r"zˈibTa",     "zˈebTa"),
    ("lexical_herb",       r"ˈeTb",        "hˈeb"),
    ("lexical_clerk",      r"klˈeTk",      "klˈɑTk"),
    ("lexical_buoy",       r"bˈui",       "bˈɔɪ"),
    ("lexical_bologna",    r"bəlˈoni",     "bəlˈonj"),
    ("lexical_schedule",   r"skˈɛʤul",    "ʃjˈɛʤul"),
    ("lexical_tissue",     r"tˈɪʃu",      "tˈɪsu"),
    ("lexical_leisure",    r"lˈiʒə",      "lˈɛʒə"),
    ("lexical_privacy",    r"pTˈIvəsi",   "pTˈɪvəsi"),
    ("lexical_lt",         r"lutˈɛnənt",  "lɛfˈɛnənt"),
    ("lexical_address",    r"əˈdɹɛs",     "ˈɑdɹɛs"),
    ("lexical_ballet",     r"bɑˈle",      "ˈbɑle"),
]
