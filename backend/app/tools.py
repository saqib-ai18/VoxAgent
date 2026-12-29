import ast
import math
import operator


# Supported arithmetic operations
BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

MAX_RESULT = 1e100


def _evaluate(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("Only numeric values are allowed.")

        if abs(node.value) > MAX_RESULT:
            raise ValueError("Number is too large.")

        return node.value

    if isinstance(node, ast.BinOp):
        operation = BINARY_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported arithmetic operation.")

        left = _evaluate(node.left)
        right = _evaluate(node.right)

        if isinstance(node.op, ast.Pow):
            if abs(right) > 100 or abs(left) > 1e10:
                raise ValueError("Exponent is too large.")

        result = operation(left, right)

        if not math.isfinite(result) or abs(result) > MAX_RESULT:
            raise ValueError("Result is too large or invalid.")

        return result

    if isinstance(node, ast.UnaryOp):
        operation = UNARY_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported unary operation.")

        return operation(_evaluate(node.operand))

    raise ValueError("Invalid or unsupported expression.")


def calculate(expression: str):
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Expression cannot be empty.")

    if len(expression) > 200:
        raise ValueError("Expression is too long.")

    try:
        tree = ast.parse(expression, mode="eval")

        if sum(1 for _ in ast.walk(tree)) > 50:
            raise ValueError("Expression is too complex.")

        return _evaluate(tree.body)

    except (SyntaxError, ZeroDivisionError, OverflowError, TypeError) as exc:
        raise ValueError("Invalid mathematical expression.") from exc