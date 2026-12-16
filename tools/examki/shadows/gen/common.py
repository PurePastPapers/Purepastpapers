"""Shared helpers for ExamKI shadow generators. Every generator returns shadows and asserts its own checks."""
from fractions import Fraction as F
import math, json, inspect

def ms(*rows):
    return [{"mark": r[0], "criterion": r[1], "accept": list(r[2:])} for r in rows]

def sh(variation, text, answer, scheme, steps, errors, figures=None, cw=None):
    return {"variation": variation, "command_word": cw, "question_text": text, "figures": figures or [],
            "answer": answer, "mark_scheme": scheme, "method_steps": steps, "common_errors": errors}

def fs(x):
    """Format a Fraction/number for question text."""
    x = F(x)
    if x.denominator == 1: return str(x.numerator)
    return f"{x.numerator}/{x.denominator}"

def dec(x, dp=None):
    x = float(x)
    if dp is None:
        s = f"{x:.10f}".rstrip('0').rstrip('.')
        return s
    return f"{x:.{dp}f}"

def is_int(x): return F(x).denominator == 1
def terminates(x):
    d = F(x).denominator
    while d % 2 == 0: d //= 2
    while d % 5 == 0: d //= 5
    return d == 1
