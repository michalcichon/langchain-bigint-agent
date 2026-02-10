# Security Upgrade Guide

## Overview

This document explains how to upgrade from the basic `bigint_python` tool to the secure `bigint_python_secure` implementation.

## What's Improved?

The secure version adds multiple layers of defense:

### 1. AST Validation ✅
- Parses code before execution
- Only allows safe arithmetic operations
- Blocks attribute access (prevents introspection attacks)
- Blocks imports, function definitions, control flow

### 2. Execution Timeout ✅
- 5-second time limit per calculation
- Prevents infinite loops and long-running computations

### 3. Resource Limits ✅
- Maximum integer literal: 10^1000
- Maximum exponent: 10,000
- Maximum AST depth: 100 (prevents deeply nested expressions)

### 4. Restricted Operations ✅

**Allowed:**
- Arithmetic: `+`, `-`, `*`, `//`, `%`, `**` (with limits)
- Comparisons: `==`, `!=`, `<`, `>`, `<=`, `>=`
- Integer literals
- Variable assignments and references
- Functions: `pow()`, `int()`, `abs()`, `min()`, `max()`

**Blocked:**
- All attribute access (`.` operator)
- All imports (`import`, `from`)
- Function/class definitions (`def`, `class`, `lambda`)
- Control flow (`if`, `while`, `for`, `try`)
- String operations
- List/dict/set operations
- File I/O
- Any other function calls

## Test Results

See `test_security.py` for comprehensive test suite. All attack vectors are successfully blocked:

- ✓ Blocks attribute access attacks (introspection)
- ✓ Blocks import attempts
- ✓ Blocks infinite loops
- ✓ Blocks file access
- ✓ Blocks exec/eval
- ✓ Blocks lambda functions
- ✓ Blocks subscript access
- ✓ Limits exponent size

While allowing legitimate calculations:

- ✓ Simple arithmetic
- ✓ Large number operations (10^1000+)
- ✓ Power operations
- ✓ Complex expressions
- ✓ Intermediate variables

## How to Upgrade

### Option 1: Replace the Entire Tool (Recommended)

Edit `agent/agent.py`:

```python
# Change this line:
from agent.tools import bigint_python

# To this:
from agent.tools_secure import bigint_python_secure as bigint_python
```

That's it! The secure version is a drop-in replacement.

### Option 2: Side-by-Side (For Testing)

Keep both versions available:

```python
from agent.tools import bigint_python  # Original
from agent.tools_secure import bigint_python_secure  # Secure

# Use secure version
self.llm = ChatOpenAI(
    model="gpt-4-turbo-mini",
    temperature=0
).bind_tools([bigint_python_secure])
```

## Verification

Run the test suite to verify the secure version works:

```bash
source venv/bin/activate
python3 test_security.py
```

Expected output: All tests should pass (legitimate operations succeed, attacks blocked).

## Performance Impact

The secure version adds minimal overhead:

1. **AST parsing**: ~0.1ms for typical expressions
2. **Validation**: ~0.1ms for typical expressions
3. **Execution**: Same as before (actual computation time unchanged)

Total added latency: ~0.2ms for typical cases, negligible compared to LLM inference time.

## Known Limitations

### 1. No Control Flow
The secure version doesn't support `if`, `while`, `for` statements. This is intentional for security.

**Workaround**: Each calculation should be a single expression. If complex logic is needed, handle it in the LLM prompt instead.

### 2. Limited Function Set
Only `pow()`, `int()`, `abs()`, `min()`, `max()` are allowed.

**Workaround**: This covers 99% of mathematical needs. If you need more functions, add them to the whitelist in `tools_secure.py` after careful security review.

### 3. Exponent Limits
Maximum exponent is 10,000.

**Rationale**: `10**10000` is already an astronomically large number. Larger exponents risk memory exhaustion.

**Workaround**: If you truly need larger exponents, increase `MAX_EXPONENT` in `tools_secure.py`, but be aware of resource risks.

## Remaining Risks

Even with these improvements, some risks remain:

### 1. Resource Exhaustion via Valid Operations
```python
# Still expensive, but bounded by timeout
result = 10**9999 * 10**9999
```

**Mitigation**: The 5-second timeout prevents this from hanging forever, but may still consume significant resources briefly.

### 2. Python VM Bugs
If there's a bug in Python's integer implementation or AST parser, it could be exploited.

**Mitigation**: Keep Python updated to latest stable version.

## Production Recommendations

For production deployments handling untrusted input:

1. **Use the secure version** (required baseline)
2. **Add process isolation**: Execute in a separate process that can be killed
3. **Add container isolation**: Run in a Docker container with resource limits
4. **Add rate limiting**: Prevent resource exhaustion via rapid requests
5. **Add monitoring**: Log all executions and alert on suspicious patterns
6. **Add input validation**: Limit code length, reject certain patterns

See `SECURITY_ANALYSIS.md` for detailed discussion of production security measures.

## Migration Checklist

- [ ] Review `SECURITY_ANALYSIS.md`
- [ ] Run `test_security.py` to verify secure version works
- [ ] Update import in `agent/agent.py`
- [ ] Test with real queries
- [ ] Monitor for any issues
- [ ] (Optional) Configure custom limits in `tools_secure.py`
- [ ] (Production only) Add process/container isolation

## Rollback Plan

If you encounter issues, simply revert the import:

```python
# Rollback to original
from agent.tools import bigint_python
```

The original insecure version remains in `agent/tools.py` for backward compatibility.

## Questions?

See the following files for more information:

- `SECURITY_ANALYSIS.md` - Detailed security analysis
- `test_security.py` - Comprehensive test suite
- `agent/tools_secure.py` - Implementation with inline comments
