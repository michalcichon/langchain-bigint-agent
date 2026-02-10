from langchain.tools import tool

@tool
def bigint_python(code: str) -> str:
    """
    Execute Python code that defines variable `result`
    using arbitrary-precision integers.
    """
    allowed_globals = {
        "__builtins__": {
            "int": int,
            "pow": pow
        }
    }
    local_vars = {}

    exec(code, allowed_globals, local_vars)

    if "result" not in local_vars:
        raise ValueError("Code must define variable `result`")

    return str(local_vars["result"])
