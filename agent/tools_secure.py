"""
Secure implementation of bigint_python tool using AST validation.
"""
import ast
import signal
from typing import Any
from contextlib import contextmanager
from langchain.tools import tool


class TimeoutError(Exception):
    """Raised when execution exceeds time limit."""
    pass


class SecurityError(Exception):
    """Raised when code violates security policies."""
    pass


@contextmanager
def time_limit(seconds: int):
    """Context manager to limit execution time."""
    def signal_handler(signum, frame):
        raise TimeoutError(f"Execution exceeded {seconds} second limit")

    # Set the signal handler and alarm
    old_handler = signal.signal(signal.SIGALRM, signal_handler)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old_handler)


class SafeASTValidator(ast.NodeVisitor):
    """
    Validates that AST only contains safe operations.

    Allowed:
    - Arithmetic operations: +, -, *, //, %, **
    - Comparisons: ==, !=, <, >, <=, >=
    - Integer literals
    - Variable assignments and references
    - Parentheses (grouping)

    Disallowed:
    - Attribute access (prevents escape via introspection)
    - Imports
    - Function/class definitions
    - Function calls (except whitelisted)
    - Control flow (if, while, for, etc.)
    - Any non-integer literals
    """

    # Maximum values to prevent resource exhaustion
    MAX_INTEGER_LITERAL = 10 ** 1000
    MAX_EXPONENT = 10000
    MAX_AST_DEPTH = 100

    def __init__(self):
        self.depth = 0
        self.max_depth_seen = 0

    def visit(self, node):
        """Override visit to track recursion depth."""
        self.depth += 1
        self.max_depth_seen = max(self.max_depth_seen, self.depth)

        if self.depth > self.MAX_AST_DEPTH:
            raise SecurityError(
                f"Code complexity too high (depth > {self.MAX_AST_DEPTH})"
            )

        try:
            return super().visit(node)
        finally:
            self.depth -= 1

    def visit_Module(self, node):
        """Allow module (top-level container)."""
        self.generic_visit(node)

    def visit_Expr(self, node):
        """Allow expression statements."""
        self.generic_visit(node)

    def visit_Assign(self, node):
        """Allow simple assignments (e.g., result = ...)."""
        # Ensure targets are just names, not attributes or subscripts
        for target in node.targets:
            if not isinstance(target, ast.Name):
                raise SecurityError(
                    "Only simple variable assignments are allowed"
                )
        self.generic_visit(node)

    def visit_Name(self, node):
        """Allow variable names."""
        self.generic_visit(node)

    def visit_Constant(self, node):
        """Allow integer constants only, with size limits."""
        if not isinstance(node.value, int):
            raise SecurityError(
                f"Only integer literals allowed, got {type(node.value).__name__}"
            )

        if abs(node.value) > self.MAX_INTEGER_LITERAL:
            raise SecurityError(
                f"Integer literal too large (max {self.MAX_INTEGER_LITERAL})"
            )

        self.generic_visit(node)

    def visit_BinOp(self, node):
        """Allow safe binary operations."""
        allowed_ops = (
            ast.Add, ast.Sub, ast.Mult, ast.FloorDiv, ast.Mod, ast.Pow
        )

        if not isinstance(node.op, allowed_ops):
            raise SecurityError(
                f"Binary operation {node.op.__class__.__name__} not allowed"
            )

        # Special check for exponentiation to prevent abuse
        if isinstance(node.op, ast.Pow):
            # If the exponent is a constant, check its value
            if isinstance(node.right, ast.Constant):
                if abs(node.right.value) > self.MAX_EXPONENT:
                    raise SecurityError(
                        f"Exponent too large (max {self.MAX_EXPONENT})"
                    )

        self.generic_visit(node)

    def visit_UnaryOp(self, node):
        """Allow unary operations (+ and -)."""
        allowed_ops = (ast.UAdd, ast.USub)

        if not isinstance(node.op, allowed_ops):
            raise SecurityError(
                f"Unary operation {node.op.__class__.__name__} not allowed"
            )

        self.generic_visit(node)

    def visit_Compare(self, node):
        """Allow comparison operations."""
        allowed_ops = (
            ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE
        )

        for op in node.ops:
            if not isinstance(op, allowed_ops):
                raise SecurityError(
                    f"Comparison operation {op.__class__.__name__} not allowed"
                )

        self.generic_visit(node)

    def visit_Call(self, node):
        """Allow only whitelisted function calls."""
        # For now, allow pow() and int() as they're safe with our constraints
        if isinstance(node.func, ast.Name):
            if node.func.id not in ['pow', 'int', 'abs', 'min', 'max']:
                raise SecurityError(
                    f"Function call '{node.func.id}' not allowed"
                )
        else:
            raise SecurityError("Only simple function calls allowed")

        self.generic_visit(node)

    # Disallow everything else by implementing generic_visit
    def generic_visit(self, node):
        """Called for all node types not explicitly handled."""
        # Define explicitly allowed node types
        allowed_nodes = (
            ast.Module, ast.Expr, ast.Assign, ast.Name, ast.Constant,
            ast.BinOp, ast.UnaryOp, ast.Compare, ast.Call,
            ast.Load, ast.Store,  # contexts for names
            # operators (handled in specific visit methods)
            ast.Add, ast.Sub, ast.Mult, ast.FloorDiv, ast.Mod, ast.Pow,
            ast.UAdd, ast.USub,
            ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE
        )

        # If this node type is not explicitly allowed, it's an error
        if not isinstance(node, allowed_nodes):
            raise SecurityError(
                f"Operation '{node.__class__.__name__}' is not allowed"
            )

        # Continue visiting child nodes
        super().generic_visit(node)


def validate_code(code: str) -> ast.Module:
    """
    Parse and validate code for safety.

    Returns the AST if valid, raises SecurityError otherwise.
    """
    try:
        tree = ast.parse(code, mode='exec')
    except SyntaxError as e:
        raise SecurityError(f"Syntax error: {e}")

    validator = SafeASTValidator()
    validator.visit(tree)

    return tree


@tool
def bigint_python_secure(code: str) -> str:
    """
    Execute Python code that defines variable `result`
    using arbitrary-precision integers.

    Security features:
    - AST validation (only safe operations allowed)
    - Execution timeout (5 seconds)
    - No attribute access (prevents sandbox escape)
    - No imports
    - No function/class definitions
    - Limited to arithmetic operations only
    """
    # Step 1: Validate the code structure
    validate_code(code)

    # Step 2: Prepare restricted environment
    allowed_globals = {
        "__builtins__": {
            "int": int,
            "pow": pow,
            "abs": abs,
            "min": min,
            "max": max,
        }
    }
    local_vars = {}

    # Step 3: Execute with timeout
    try:
        with time_limit(5):
            exec(code, allowed_globals, local_vars)
    except TimeoutError as e:
        raise TimeoutError(f"Calculation took too long: {e}")

    # Step 4: Check result exists
    if "result" not in local_vars:
        raise ValueError("Code must define variable `result`")

    # Step 5: Validate result is an integer
    result = local_vars["result"]
    if not isinstance(result, int):
        raise ValueError(f"Result must be an integer, got {type(result).__name__}")

    # Step 6: Return as string to preserve precision
    return str(result)


# For backward compatibility, create an alias
bigint_python = bigint_python_secure
