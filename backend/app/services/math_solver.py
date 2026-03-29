import re
from sympy import sympify, diff, symbols

x = symbols('x')


def preprocess_expression(expr: str):
    # 🔥 convert 3x → 3*x
    expr = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', expr)

    # 🔥 convert x2 → x*2 (optional)
    expr = re.sub(r'([a-zA-Z])(\d)', r'\1*\2', expr)

    return expr


def is_math_query(query: str) -> bool:
    keywords = ["sqrt", "log", "diff", "+", "-", "*", "/", "^"]
    return any(k in query.lower() for k in keywords)


def solve_math(query: str):
    try:
        q = query.lower().replace("^", "**").strip()

        # 🔥 HANDLE diff(...)
        if q.startswith("diff"):
            expr_str = q.replace("diff", "").strip("() ")
            expr_str = preprocess_expression(expr_str)

            expr = sympify(expr_str)
            result = diff(expr, x)

            return str(result)

        # 🔥 HANDLE sqrt / others
        expr_str = preprocess_expression(q)

        expr = sympify(expr_str)
        return str(expr.evalf())

    except Exception as e:
        print("Math error:", e)
        return None