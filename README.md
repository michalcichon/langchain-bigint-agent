# LangChain BigInt Agent

A minimal example of a LangChain agent that performs **correct arithmetic
on arbitrarily large integers** by delegating all calculations to Python.

## Key idea

- LLM **never performs arithmetic**
- LLM generates Python code only
- Python executes using arbitrary-precision integers
- Result is returned as a string (no precision loss)

## Requirements

- Python 3.10+
- OpenAI-compatible API key

## Install

```bash
pip install -U langchain langchain-openai python-dotenv
```

## Run

```bash
cp .env.example .env
python main.py
```

## Example query

```
Compute (10^1000 + 7) * (10^500 - 3)
```

## ⚠️ Security note
This example uses exec() for clarity.
For production:
- parse AST
- whitelist operators
- sandbox execution
