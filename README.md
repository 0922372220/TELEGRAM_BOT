# Telegram GPT Bot - Mr.P Assistant

## Cấu hình
Tạo biến môi trường trong Render:
- TELEGRAM_BOT_TOKEN = <token Telegram>
- OPENAI_API_KEY = <OpenAI key>

## Deploy
1. Push code lên GitHub
2. Render -> New Web Service -> Python 3
   - Build command: pip install -r requirements.txt
   - Start command: python telegram_gpt_bot.py
3. Thêm Env Vars
4. Deploy và test /start trong Telegram
