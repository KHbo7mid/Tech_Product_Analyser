# TunisianTechProductAnalysor

pipeline: scrape with Playwright → store in TinyDB → send products to local LLM (ollama / llama2) for analysis and recommendations.

## Features
- Playwright-based scraping (headless, JS rendering)
- TinyDB for compact JSON storage
- Send product records to ollama (llama2) for analysis & recommendations
- Config-driven, scriptable steps

## Tech
- Python 3.8+
- Key libs: playwright, tinydb, langchain,streamlit
- Local LLM: ollama (model: llama2)


