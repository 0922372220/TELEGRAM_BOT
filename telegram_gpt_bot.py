#!/usr/bin/env python3
# coding: utf-8

import os, logging
from collections import deque
from typing import Dict, List
import telebot, openai

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5")

if not TELEGRAM_TOKEN or not OPENAI_API_KEY:
    raise RuntimeError("Env TELEGRAM_BOT_TOKEN and OPENAI_API_KEY must be set")

openai.api_key = OPENAI_API_KEY
bot = telebot.TeleBot(TELEGRAM_TOKEN, parse_mode="HTML")
user_context: Dict[int, deque] = {}

def ensure_context(uid: int):
    if uid not in user_context:
        user_context[uid] = deque(maxlen=24)

def push_user(uid: int, text: str):
    ensure_context(uid); user_context[uid].append({"role":"user","content":text})

def push_assistant(uid: int, text: str):
    ensure_context(uid); user_context[uid].append({"role":"assistant","content":text})

def build_messages(uid: int, system_prompt=None) -> List[dict]:
    ensure_context(uid)
    msgs = []
    if system_prompt: msgs.append({"role":"system","content":system_prompt})
    msgs.extend(list(user_context[uid]))
    return msgs

SYSTEM_PROMPT = "Bạn là trợ lý giám định bảo hiểm xe cơ giới cho Mr.P."

def safe_openai_chat(messages: List[dict], max_tokens=800, temperature=0.2):
    resp = openai.ChatCompletion.create(
        model=OPENAI_MODEL,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens
    )
    return resp["choices"][0]["message"]["content"].strip()

@bot.message_handler(commands=['start'])
def cmd_start(msg):
    user_context[msg.from_user.id]=deque(maxlen=24)
    bot.reply_to(msg,"Chào! Tôi là trợ lý giám định bảo hiểm xe cơ giới (Mr.P assistant).")

@bot.message_handler(func=lambda m: True, content_types=['text'])
def handle_text(msg):
    uid=msg.from_user.id; text=msg.text.strip()
    push_user(uid,text)
    msgs=build_messages(uid,SYSTEM_PROMPT)
    ans=safe_openai_chat(msgs)
    push_assistant(uid,ans)
    bot.reply_to(msg,ans)

if __name__=='__main__':
    bot.infinity_polling(timeout=60,long_polling_timeout=60)
