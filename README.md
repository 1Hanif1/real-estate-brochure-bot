# Brochure Bot

A Streamlit chatbot that answers home buyers' questions using a property brochure PDF. It uses Claude Haiku 4.5 through OpenRouter.

The included brochure, Skyline Gardens in Thane, is made up. The developer, prices and contact details are fictional.

## How it works

1. `pypdf` extracts the text from the brochure.
2. The text goes into the system prompt, along with tone, rules and example replies.
3. The model works in a `<scratchpad>`, then replies in `<assistant-response>` tags. Only the reply is shown in the chat.

## Setup

You need Python 3.12 or newer and an [OpenRouter API key](https://openrouter.ai/keys).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add your API key to `.env`, then start the app from the project folder:

```bash
streamlit run app.py
```

## Files

| File | Purpose |
| --- | --- |
| `app.py` | The chatbot |
| `skyline-gardens-thane.pdf` | Sample brochure |
| `test-question-replies.txt` | Sample questions and the bot's replies |
| `.env.example` | Template for your `.env` file |
