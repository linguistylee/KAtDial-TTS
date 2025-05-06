# KArtDial-TTS  
**Knowledge-driven Articulatory Dialectal Text-to-Speech**  
USC Signal Analysis and Interpretation Laboratory (SAIL)

KArtDial-TTS is a rule-based phonological transformation system that generates aligned phoneme transcriptions between American English (SAE) and British English (SBE). It is designed for dialect-aware text-to-speech (TTS) synthesis pipelines and preserves segment-level alignment for duration modeling.

---

## 🔧 Features

- ✅ Rule-based US→UK IPA conversion
  - Rhoticity (r-dropping)
  - Flapping (e.g., *city*)
  - Glottalization (e.g., *beaten*)
  - Vowel shifts (e.g., *cot*, *bath*)
  - Yod retention and coalescence (e.g., *tune*, *duty*)
  - Lexical overrides (e.g., *schedule*, *leisure*)
- 🎯 Segment-preserving phoneme mapping using the Misaki phoneme set
- 🔄 Compatible with streaming synthesis pipelines requiring aligned durations

---

## 📁 Repository Structure

<pre>
KArtDial-TTS/
├── examples/
│   ├── example_alignment.txt
│   ├── ex001_us.wav
│   └── ex001_uk.wav
├── scripts/
│   └── us_to_uk_phonology_KArtDial.py
├── data/
│   ├── filelist_vctk_misaki_train_us_with_uk_KArtDial.txt
│   └── filelist_vctk_misaki_test_us_with_uk_KArtDial.txt
├── README.md
├── LICENSE
└── CITATION.cff
</pre>

---

## 🎧 Example: US–UK IPA Alignment via KArtDial

This example demonstrates rule-based phonological conversion from American English (SAE) to British English (SBE) using the Misaki phoneme set as input.

**Text**  
> *The proposals are to be debated on Monday by city councillors.*

**Phoneme Alignments**  

| Variant   | IPA (Misaki Phoneme Set) |
|-----------|---------------------------|
| US Input  | ðə pɹəpˈOzᵊlz ɑɹ tə bi dᵻbˈATᵻd ˌɔn mˈʌndˌA bI sˈɪTi kˈWnsᵊləɹz |
| UK Output | ðə pɹəpˈQzᵊlz ɒə tə bɪ dᵻbˈAtᵻd ˌɔn mˈʌndˌA bI sˈɪtɪ kˈWnsᵊləəz |

**Audio Samples**  
Click to listen to the US and UK versions produced from aligned phoneme transcriptions:

- 🎧 [ex001_us.wav](examples/ex001_us.wav) — American English (SAE)
- 🎧 [ex001_uk.wav](examples/ex001_uk.wav) — British English (SBE, KArtDial-converted)

---

## 📄 Data

- `filelist_vctk_misaki_train_us_with_uk_KArtDial.txt` — Training examples (US–UK aligned)
- `filelist_vctk_misaki_test_us_with_uk_KArtDial.txt` — Test examples (unseen speakers/utterances)
- `example_alignment.txt` — Small demo sample for this repository

---

## 🧠 Code

- `us_to_uk_phonology_KArtDial.py` — Core rule engine that applies regex-based transformations to Misaki phoneme strings

---

## 📚 Citation

If you use KArtDial-TTS, please cite:

```bibtex
@misc{KArtDialTTS,
  author       = {Lee, Cynthia Yoonjeong},
  title        = {KArtDial-TTS: Knowledge-driven Articulatory Dialectal Text-to-Speech},
  year         = {2025},
  howpublished = {\url{https://github.com/linguistylee/KArtDial-TTS}},
  note         = {ORCID: https://orcid.org/0000-0003-1323-049X}
}
```
A CITATION.cff file is also included for GitHub-integrated citation export in APA, BibTeX, RIS, and other formats.

---

## 📜 License

This project is licensed under the terms of the [MIT License](LICENSE).

You are free to use, modify, and distribute this software in academic, commercial, or personal projects, provided that proper attribution is given.
