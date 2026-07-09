# Composio AI Research Agent

This repository contains the AI Research Agent built for the Composio Take-Home Assignment.

## Features
- Automated research pipeline using `Langchain`, `Composio`, and OpenAI.
- Uses `duckduckgo-search` to dynamically scrape documentation, authentication methods, and API details.
- Structures output into a validated Pydantic schema suitable for JSON/CSV datasets.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Set your OpenAI API Key:
   ```bash
   export OPENAI_API_KEY="your-api-key"
   ```
3. Ensure `data/apps.csv` is populated with the 100 apps.

## Running the Agent

```bash
python run_agent.py
```

The output will be saved to `data/results.json` and `data/results.csv`.
