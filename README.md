# LangChain BigInt Agent

A LangChain agent that performs **correct arithmetic on arbitrarily large integers** by delegating all calculations to Python. Supports both mathematical calculations and general conversation.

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
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -U langchain langchain-openai python-dotenv
```

## Run

```bash
# Setup (first time only)
cp .env.example .env
# Edit .env and add your OpenAI API key

# Run the interactive agent
source venv/bin/activate
python3 main.py
```

## Example Usage

The agent handles both calculations and general conversation:

```
You: Compute (10^1000 + 7) * (10^500 - 3)
Agent: [large number result]

You: what do you think about penguins?
Agent: I think penguins are fascinating creatures! ...

You: exit
Goodbye!
```

## Security

### ⚠️ Basic Version (For Learning)

The basic implementation (`agent/tools.py`) uses `exec()` with limited builtins. **Not secure for untrusted input.**

### ✅ Secure Version (Recommended)

A secure implementation is available in `agent/tools_secure.py` with:

- **AST validation** - Only allows safe arithmetic operations
- **Execution timeout** - 5-second limit prevents infinite loops
- **Resource limits** - Prevents memory exhaustion
- **Zero attribute access** - Blocks introspection attacks

**All attack vectors blocked** while maintaining full arithmetic capability.

To use the secure version, see **[SECURITY_UPGRADE.md](SECURITY_UPGRADE.md)**.

### Security Documentation

- **[SECURITY_SUMMARY.md](SECURITY_SUMMARY.md)** - Quick overview of security improvements
- **[SECURITY_ANALYSIS.md](SECURITY_ANALYSIS.md)** - Detailed vulnerability analysis
- **[SECURITY_UPGRADE.md](SECURITY_UPGRADE.md)** - Step-by-step upgrade guide
- **[test_security.py](test_security.py)** - Comprehensive test suite (23 tests)
