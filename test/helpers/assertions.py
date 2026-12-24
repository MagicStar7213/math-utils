"""Comparaciones con mensajes legibles para matrices, expresiones y vectores."""

from __future__ import annotations

import sympy
from sympy import Matrix, pretty

from mathutils.geometry.vector import Vector


def _is_zero(expr) -> bool:
    try:
        return sympy.simplify(expr) == 0
    except Exception:
        return False


def assert_expr_equal(actual, expected, message: str = "") -> None:
    diff = sympy.simplify(actual - expected)
    assert diff == 0, (
        f"{message}\nEsperado: {expected!r}\nObtenido: {actual!r}\nDiferencia: {diff!r}"
    )


def assert_matrix_equal(actual, expected, message: str = "") -> None:
    assert isinstance(actual, Matrix), f"{message}\nSe esperaba una matriz, pero llegó {type(actual).__name__}: {actual!r}"
    expected = Matrix(expected)
    assert actual.shape == expected.shape, (
        f"{message}\nDimensiones distintas.\n"
        f"Esperado ({expected.shape}):\n{pretty(expected)}\n"
        f"Obtenido ({actual.shape}):\n{pretty(actual)}"
    )
    diff = actual - expected
    assert all(_is_zero(x) for x in diff), (
        f"{message}\nMatriz distinta.\n"
        f"Esperado:\n{pretty(expected)}\n"
        f"Obtenido:\n{pretty(actual)}\n"
        f"Diferencia:\n{pretty(diff)}"
    )


def assert_vector_equal(actual, expected, message: str = "") -> None:
    actual_components = (
        actual.components if isinstance(actual, Vector) else tuple(actual)
    )
    expected_components = tuple(expected)
    assert len(actual_components) == len(expected_components), (
        f"{message}\nVector de dimensión distinta: "
        f"{actual_components!r} != {expected_components!r}"
    )
    for a, b in zip(actual_components, expected_components):
        assert _is_zero(a - b), (
            f"{message}\nVector distinto: {actual_components!r} != {expected_components!r}"
        )


def assert_output_contains(output: str, *fragments: str) -> None:
    for fragment in fragments:
        assert fragment in output, f"No se encontró {fragment!r} en la salida:\n{output}"


def assert_no_traceback(*outputs: str) -> None:
    for output in outputs:
        assert "Traceback (most recent call last)" not in output, (
            f"La salida contiene un traceback no controlado:\n{output}"
        )
