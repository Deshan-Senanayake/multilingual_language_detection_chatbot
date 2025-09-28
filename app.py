import gradio as gr
from core.detection import detect_language
from core.routing import choose_language
from core.unibot import reply

DEBUG = True

def respond(message: str, history, last_lang):



    det = detect_language(message or "")
    lang = choose_language(det, last_lang=last_lang)
    text = reply(message or "", lang)

    if DEBUG:
        langs = ",".join(det.get("languages", [])) or "-"
        text += f"\n\n———\n[debug] primary={det.get('primary')} languages={langs} last={last_lang or '-'}"

    # return message, and update the state with the new last_lang
    return text, lang

demo = gr.ChatInterface(
    fn=respond,
    additional_inputs=[gr.State(value=None)],     # last_lang in
    additional_outputs=[gr.State(value=None)],    # last_lang out
    title="Multilingual Chatbot — Single Bot",
    description="One bot, three languages. Mixed messages prefer local scripts."
)

if __name__ == "__main__":
    demo.launch()
