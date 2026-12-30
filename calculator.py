"""Bounded arithmetic evaluator: never runs Python code."""
import ast
import math
import operator

_OPERATORS = {
    ast.Add: (operator.add, "+"), ast.Sub: (operator.sub, "-"),
    ast.Mult: (operator.mul, "*"), ast.Div: (operator.truediv, "/"),
    ast.FloorDiv: (operator.floordiv, "//"), ast.Mod: (operator.mod, "%"),
    ast.Pow: (operator.pow, "**"),
}
_LIMIT = 10**12


def calculate(expression: str) -> dict:
    """Evaluate nested arithmetic and report intermediate steps."""
    steps = []

    def bound(value):
        if type(value) not in (int, float) or not math.isfinite(value) or abs(value) > _LIMIT:
            raise ValueError("Numbers and intermediate results must be finite and at most 10^12 in magnitude.")
        return value

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return bound(node.value)
        if isinstance(node, ast.UnaryOp) and type(node.op) in (ast.UAdd, ast.USub):
            value = visit(node.operand)
            return bound(value if isinstance(node.op, ast.UAdd) else -value)
        if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
            left, right = visit(node.left), visit(node.right)
            operation, symbol = _OPERATORS[type(node.op)]
            if isinstance(node.op, ast.Pow) and abs(right) > 12:
                raise ValueError("Exponents must be between -12 and 12.")
            result = bound(operation(left, right))
            steps.append(f"{left} {symbol} {right} = {result}")
            return result
        raise ValueError("Only numbers, parentheses, +, -, *, /, //, %, and ** are allowed.")

    try:
        expression = expression.strip()
        if not expression or len(expression) > 250:
            raise ValueError("Enter an arithmetic expression of 1–250 characters.")
        tree = ast.parse(expression, mode="eval")
        if sum(1 for _ in ast.walk(tree)) > 100:
            raise ValueError("Expression is too complex.")
        result = visit(tree.body)
        return {"ok": True, "expression": expression, "result": result, "steps": steps}
    except ZeroDivisionError:
        return {"ok": False, "error": "Division by zero is not allowed."}
    except (SyntaxError, ValueError, TypeError, OverflowError, RecursionError):
        return {"ok": False, "error": "Invalid or out-of-range arithmetic. Use ordinary numbers and arithmetic operators."}
