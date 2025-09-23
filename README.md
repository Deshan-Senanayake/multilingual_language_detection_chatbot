# Multilingual Language-Detection Chatbot From Scratch (Sinhala • Tamil • English)

This is a **fully local, zero-cost** prototype that detects the user's language (Sinhala, Tamil, or English — including simple code-mix) and replies **in the same language**. It uses only open‑source, offline‑friendly libraries (Gradio + regex).

## 🧭 Features
- Unicode **script-based detector** for Sinhala (සිංහල), Tamil (தமிழ்), and English (Latin) with **token-level tagging** and **code-mix handling**.
- **Routing** to language-specific handlers (si/ta/en) and **tri-lingual responses**.
- Tiny **FAQ knowledge base** in three languages + utilities for **time/date** responses (Asia/Colombo).
- **Web chat UI** using Gradio that feels like a messaging app.
- Clean, extensible code: you can add intents, new responses, or plug in ML later (FastText, HF models).

<img width="570" height="320" alt="image" src="https://github.com/user-attachments/assets/554603e3-591e-4085-888e-b78bfecfe50a" />
<img width="1759" height="865" alt="image" src="https://github.com/user-attachments/assets/cdc90227-e1a2-4f91-b5d5-4dfb781aaee7" />

---

## 🧱 Architecture (ASCII)
```
┌─────────────────────────┐
│        Web UI           │  (Gradio ChatInterface)
└─────────────┬───────────┘
              │ user text
      ┌───────▼──────────────────────────┐
      │  core/detection.py               │  (Unicode script counts + token tagger)
      │  • classify_token(token)         │
      │  • detect_languages(text)        │
      │  • detect_language(text)         │ → {primary, languages, per_token}
      └───────┬──────────────────────────┘
              │ detect_result
      ┌───────▼──────────────────┐
      │  core/routing.py         │  (choose primary language: si/ta/en/mixed)
      └───────┬──────────────────┘
              │ primary_lang
      ┌───────▼──────────────────┐
      │  core/handlers.py        │  (rule/FAQ handlers per language)
      │  • reply_en/si/ta        │
      │  • tiny tri-lingual KB   │
      └───────┬──────────────────┘
              │ response text
      ┌───────▼──────────────────┐
      │  app.py                  │  (returns the localized text back to UI)
      └──────────────────────────┘
```

---

## 🚀 Quickstart

> **Prereqs:** Python 3.9+ recommended.

1) **Create a venv & install deps**
```bash
cd multilingual_chatbot_scratch
python -m venv .venv && source .venv/bin/activate  # (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
```

2) **Run the chat UI**
```bash
python app.py
```
Gradio will print a local URL. Open it and start chatting in Sinhala, Tamil, or English.

3) **(Optional) CLI mode**
```bash
python scripts/run_cli.py
```

---

## 🧪 Try these examples

- **Sinhala**: `හෙලෝ` / `ඔබට ස්තුතියි` / `අද කෙනෙද?` / `දැන් වේලාව කීයද?`
- **Tamil**: `வணக்கம்` / `நன்றி` / `இன்று தேதி என்ன?` / `இப்போது நேரம் என்ன?`
- **English**: `hello` / `thanks` / `what's today's date?` / `what time is it now?`
- **Code-mix**: `Hi ආයුබෝවන්` / `vanakkam Good morning`

---

## 🧩 Extend it

- Add FAQs: edit `data/faq_en.json`, `data/faq_si.json`, `data/faq_ta.json`.
- Add new intents: extend keyword lists in `core/handlers.py`.
- Improve detection: plug FastText in `core/detection.py` (see TODO stub).
- Add ML for Q&A: call a local retriever/generative model inside handlers.

---

## 🕰 Timezone

The bot formats time/date in **Asia/Colombo** by default (see `core/utils.py`).

---

## 📦 Packaging

For a single‑file binary (optional), consider [PyInstaller](https://pyinstaller.org/) locally:
```bash
pip install pyinstaller
pyinstaller --onefile app.py
```

---

## ⚠️ Notes

- This is a prototype. The knowledge base is tiny and intentionally non‑controversial.
- Script‑based detection works very well for Sinhala/Tamil when users type in native script. Transliteration (Singlish/Tanglish) is **not** fully handled; you can implement heuristics or add FastText.
- No internet required; runs fully offline.
