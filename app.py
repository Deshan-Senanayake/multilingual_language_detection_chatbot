# -*- coding: utf-8 -*-
import gradio as gr
from core.detection import detect_language
from core.routing import choose_language
from core.handlers import reply_en, reply_si, reply_ta

DEBUG = True  # set False to hide detection debug

def respond(message, history):
    det = detect_language(message or "")
    lang = choose_language(det)
    if lang == "si":
        reply = reply_si(message or "")
    elif lang == "ta":
        reply = reply_ta(message or "")
    else:
        reply = reply_en(message or "")

    if DEBUG:
        # Append a small debug footer showing detection info
        langs = ",".join(det.get("languages", [])) or "-"
        reply = f"{reply}\n\n———\n[debug] primary={det.get('primary')} languages={langs}"

    return reply

demo = gr.ChatInterface(
    fn=respond,
    title="Multilingual Chatbot (Sinhala • Tamil • English) — From Scratch",
    description="Type in Sinhala, Tamil, or English. The bot detects your language and replies in the same language. Runs fully offline.",
)

if __name__ == "__main__":
    demo.launch()
