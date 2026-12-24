"""Entornos limpios para ejecutar el parser de matrices y el de geometría."""

from __future__ import annotations

from sympy import Add, Integer, Line3D, Mul, Point3D, Rational, Symbol

from mathutils.geometry.geometry import VPlane
from mathutils.geometry.vector import Vector
from mathutils.matrices.utils import SPECIAL_OPS, Matrix


def matrix_env() -> dict:
    return {
        "classes": [Matrix, Symbol, Mul, Add, Rational, Integer],
        "vars": {},
        "whitelist": [op[1].__name__ for op in SPECIAL_OPS],
        "attrs": ["L", "U"],
    }


def geometry_env() -> dict:
    return {
        "classes": [Vector, VPlane, Line3D, Point3D],
        "whitelist": [],
        "vars": {},
    }


def define(env: dict, *raw_expressions: str):
    """Procesa definiciones de geometría y devuelve el entorno actualizado."""
    from mathutils.geometry.geometry import process_geometry

    for raw in raw_expressions:
        processed, env = process_geometry(raw, env)
        if processed is not None:
            raise AssertionError(
                f"Se esperaba una definición, pero {raw!r} devolvió {processed!r}"
            )
    return env
