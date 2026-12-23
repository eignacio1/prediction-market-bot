"""An assert that ends in `or True` can never fail (four were found in W172.8). None may exist."""
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def always_true(src: str) -> list[int]:
    out = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Assert):
            t = n.test
            parts = t.values if isinstance(t, ast.BoolOp) and isinstance(t.op, ast.Or) else [t]
            if any(isinstance(p, ast.Constant) and p.value for p in parts) or (isinstance(t, ast.Tuple) and t.elts):
                out.append(n.lineno)
    return out


def test_the_detector_sees_them():
    assert always_true("assert x == 1 or True") == [1] and always_true("assert (x, 'msg')") == [1]
    assert always_true("assert x or y") == []


def test_no_assert_is_always_true():
    bad = [f"{f.name}:{i}" for f in sorted(ROOT.rglob("test_*.py")) for i in always_true(f.read_text())]
    assert not bad, bad
