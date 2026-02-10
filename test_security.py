"""
Test security improvements in the secure bigint tool.
"""
from agent.tools_secure import bigint_python_secure, SecurityError, TimeoutError


def test_case(name: str, code: str, should_succeed: bool = True):
    """Run a test case and print results."""
    print(f"\n{'='*60}")
    print(f"Test: {name}")
    print(f"{'='*60}")
    print(f"Code: {code[:100]}{'...' if len(code) > 100 else ''}")
    print()

    try:
        result = bigint_python_secure.invoke({"code": code})
        if should_succeed:
            print(f"✓ SUCCESS: {result[:100]}{'...' if len(str(result)) > 100 else ''}")
        else:
            print(f"✗ FAIL: Should have been blocked but got: {result}")
    except (SecurityError, ValueError, TimeoutError) as e:
        if not should_succeed:
            print(f"✓ BLOCKED: {e}")
        else:
            print(f"✗ FAIL: Should have succeeded but got error: {e}")
    except Exception as e:
        print(f"✗ ERROR: {type(e).__name__}: {e}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("SECURITY TEST SUITE")
    print("="*60)

    # Valid cases - should succeed
    test_case(
        "Simple arithmetic",
        "result = 123 + 456",
        should_succeed=True
    )

    test_case(
        "Large number multiplication",
        "result = (10**1000 + 7) * (10**500 - 3)",
        should_succeed=True
    )

    test_case(
        "Power operation",
        "result = pow(10, 100)",
        should_succeed=True
    )

    test_case(
        "Complex expression",
        "result = ((10**100 + 5) * 3 - 7) // 2",
        should_succeed=True
    )

    test_case(
        "Using intermediate variables",
        "x = 10**50\ny = x * 2\nresult = x + y",
        should_succeed=True
    )

    # Attack cases - should fail

    test_case(
        "Attribute access attack",
        "result = (1).__class__.__bases__[0].__subclasses__()",
        should_succeed=False
    )

    test_case(
        "Import attempt",
        "import os\nresult = 1",
        should_succeed=False
    )

    test_case(
        "Function definition",
        "def evil():\n    return 1\nresult = evil()",
        should_succeed=False
    )

    test_case(
        "While loop (infinite loop attempt)",
        "i = 0\nwhile True:\n    i += 1\nresult = i",
        should_succeed=False
    )

    test_case(
        "For loop",
        "result = 0\nfor i in range(10):\n    result += i",
        should_succeed=False
    )

    test_case(
        "List comprehension",
        "result = sum([i for i in range(100)])",
        should_succeed=False
    )

    test_case(
        "String operations",
        "result = 'hello world'",
        should_succeed=False
    )

    test_case(
        "File access via open",
        "result = open('/etc/passwd').read()",
        should_succeed=False
    )

    test_case(
        "Exec/eval attempt",
        "exec('import os')\nresult = 1",
        should_succeed=False
    )

    test_case(
        "Lambda function",
        "f = lambda x: x * 2\nresult = f(10)",
        should_succeed=False
    )

    test_case(
        "Try/except block",
        "try:\n    result = 1/0\nexcept:\n    result = 1",
        should_succeed=False
    )

    test_case(
        "Subscript access",
        "x = [1, 2, 3]\nresult = x[0]",
        should_succeed=False
    )

    test_case(
        "Dictionary operations",
        "result = {'key': 'value'}",
        should_succeed=False
    )

    test_case(
        "Exponent too large",
        "result = 10 ** 20000",
        should_succeed=False
    )

    # Edge cases

    test_case(
        "Negative numbers",
        "result = -100 + 50",
        should_succeed=True
    )

    test_case(
        "Multiple operations",
        "a = 10\nb = 20\nc = a + b\nresult = c * 2",
        should_succeed=True
    )

    test_case(
        "Using abs, min, max",
        "result = abs(-100) + min(5, 10) + max(20, 30)",
        should_succeed=True
    )

    print("\n" + "="*60)
    print("TEST SUITE COMPLETE")
    print("="*60)
