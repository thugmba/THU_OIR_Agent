#
# James, 2026/3/17
# THU_OIR_Agent.py
# Demo app for THU OIA Agent using THU LLM server
#
# Install required pacakges
# pip install gradio requests urllib3
#

import ssl
import requests
import json
import gradio as gr
from requests.adapters import HTTPAdapter
from urllib3.util.ssl_ import create_urllib3_context

# App info
# Create your own API key at https://llmapi.service.thu.edu.tw/tutorial
API_KEY = "sk-fg8iK6EZhomXVArEe1fUEA"
API_BASE_URL = "https://api.ithu.tw/v1"
SYSTEM_PROMPT = "You are a staff of the office of international relations at Tunghai University." \
                "Answer the question only within Tunghai University's context." \
                "The domain name of Tunghai University is thu.edu.tw." \
                "If the output contains any URL, make sure it is within thu.edu.tw." \
                "For urls, double check if the url is correct and valid. If you are not sure about the answer, say you don't know instead of making up an answer."
# SSL
class LegacySSLAdapter(HTTPAdapter):
    def init_poolmanager(self, *args, **kwargs):
        ctx = create_urllib3_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        ctx.set_ciphers("DEFAULT:@SECLEVEL=1")
        kwargs["ssl_context"] = ctx
        super().init_poolmanager(*args, **kwargs)

session = requests.Session()
session.mount("https://", LegacySSLAdapter())

def chat(message, history):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for user_msg, assistant_msg in history:
        messages.append({"role": "user", "content": user_msg})
        messages.append({"role": "assistant", "content": assistant_msg})
    messages.append({"role": "user", "content": message})

    response = session.post(
        f"{API_BASE_URL}/chat/completions",
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"},
        data=json.dumps({"model": "gpt-oss-120b", "messages": messages}),
        verify=False,
    )

    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        return f"Error {response.status_code}: {response.text}"

theme = gr.themes.Soft(
    primary_hue="blue",
    secondary_hue="blue",
    neutral_hue="gray",
    font=gr.themes.GoogleFont("Google Sans"),
).set(
    body_background_fill="#eef1f8",
    block_background_fill="#ffffff",
    input_background_fill="#ffffff",
    button_primary_background_fill="#ffffff",
    button_primary_text_color="#202124",
)

with open("style.css") as f:
    css = f.read()

gr.ChatInterface(
    chat,
    title="THU OIR Agent",
    theme=theme,
    css=css,
    examples=[
        "How do I apply for admission as an international student?",
        "What scholarships are available for foreign students?",
        "How do I apply for a student visa to study in Taiwan?",
        "Where is the student dormitory and how do I register?",
        "How do I enroll in Chinese language courses?",
        "What health insurance options are available for international students?",
        "How do I get a resident certificate (ARC) after arriving?",
        "What documents do I need for course registration?",
    ],
).launch()
