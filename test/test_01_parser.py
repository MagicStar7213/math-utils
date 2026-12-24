"""Tests del evaluador seguro y de la sintaxis aceptada por el parser."""

from __future__ import annotations

import pytest
from sympy import Matrix

from mathutils.geometry.vector import Vector
from mathutils.matrices.utils import Matrix as ProgramMatrix
from mathutils.parser import ALLOWED_FUNCTIONS, OPS, SafeEval, construct_string, safe_eval

from helpers.assertions import assert_expr_equal, assert_vector_equal


def parser_env() -> dict:
    return {
        "classes": [Vector, ProgramMatrix],
        "vars": {},
        "whitelist": [],
        "attrs": ["L", "U"],
    }


class TestArithmetic:
    @pytest.mark.parametrize(
        "code, expected",
        [
            ("2+3*4", 14),
            ("(2+3)*4", 20),
            ("-5", -5),
            ("-(2+3)", -5),
            ("2--3", 5),
            ("2**3", 8),
            ("2^3", 8),
            ("1/2", 0.5),
            ("4/2", 2.0),
        ],
        ids=[
            "PARSER-ARITH-01",
            "PARSER-ARITH-02",
            "PARSER-ARITH-03",
            "PARSER-ARITH-04",
            "PARSER-ARITH-05",
            "PARSER-ARITH-06",
            "PARSER-ARITH-07",
            "PARSER-ARITH-08",
            "PARSER-ARITH-09",
        ],
    )
    def test_arithmetic_and_precedence(self, code, expected):
        result, _ = safe_eval(code, parser_env())
        assert result == pytest.approx(expected)

    def test_power_with_caret_is_converted(self):
        result, _ = safe_eval("2^3", parser_env())
        assert result == 8

    def test_division_is_float_in_direct_parser(self):
        # El parser directo usa eval de Python; la exactitud de fracciones se
        # consigue al construir matrices con parse_expr.
        result, _ = safe_eval("1/2", parser_env())
        assert result == 0.5


class TestAssignments:
    def test_assignment_stores_value(self):
        env = parser_env()
        result, env = safe_eval("x=5", env)
        assert result is None
        assert env["vars"]["x"] == 5

    def test_assignment_can_be_reused(self):
        env = parser_env()
        _, env = safe_eval("x=5", env)
        result, env = safe_eval("x*2", env)
        assert result == 10

    def test_assignment_with_expression(self):
        env = parser_env()
        _, env = safe_eval("y=2+3*4", env)
        assert env["vars"]["y"] == 14

    def test_invalid_assignment_target(self):
        env = parser_env()
        with pytest.raises(ValueError):
            safe_eval("[a, b] = [1, 2]", env)

    def test_assignment_to_attribute_is_rejected(self):
        env = parser_env()
        with pytest.raises(ValueError):
            safe_eval("x.y = 1", env)


class TestNamesAndFunctions:
    def test_undefined_name(self):
        with pytest.raises(NameError):
            safe_eval("x + 1", parser_env())

    @pytest.mark.parametrize(
        "function",
        ["sqrt", "sin", "cos", "tan", "asin", "acos", "atan", "max", "min"],
        ids=[f"PARSER-FUNC-{i:02d}" for i in range(1, 10)],
    )
    def test_allowed_functions_are_whitelisted(self, function):
        assert function in ALLOWED_FUNCTIONS

    def test_sqrt_function(self):
        result, _ = safe_eval("sqrt(9)", parser_env())
        assert_expr_equal(result, 3)

    def test_sin_function(self):
        result, _ = safe_eval("sin(0)", parser_env())
        assert_expr_equal(result, 0)

    def test_max_function(self):
        result, _ = safe_eval("max(1, 2)", parser_env())
        assert result == 2

    def test_min_function(self):
        result, _ = safe_eval("min(1, 2)", parser_env())
        assert result == 1

    def test_unknown_function_is_rejected(self):
        with pytest.raises(ValueError):
            safe_eval("eval('1+1')", parser_env())

    def test_import_is_rejected(self):
        with pytest.raises((ValueError, NameError)):
            safe_eval("__import__('os')", parser_env())

    def test_open_is_rejected(self):
        with pytest.raises((ValueError, NameError)):
            safe_eval("open('archivo')", parser_env())

    def test_exec_is_rejected(self):
        with pytest.raises((ValueError, NameError)):
            safe_eval("exec('print(1)')", parser_env())


class TestVectorsAndLists:
    def test_tuple_becomes_vector(self):
        result, _ = safe_eval("(1, 2, 3)", parser_env())
        assert isinstance(result, Vector)
        assert_vector_equal(result, (1, 2, 3))

    def test_two_dimensional_vector(self):
        result, _ = safe_eval("(1, 2)", parser_env())
        assert isinstance(result, Vector)
        assert_vector_equal(result, (1, 2))

    def test_nested_tuple_is_rejected(self):
        with pytest.raises(ValueError):
            safe_eval("((1, 2), (3, 4))", parser_env())

    def test_list_literal_is_allowed(self):
        result, _ = safe_eval("[1, 2, 3]", parser_env())
        assert result == [1, 2, 3]

    def test_list_target_is_rejected(self):
        with pytest.raises(ValueError):
            safe_eval("[a, b] = [1, 2]", parser_env())


class TestAttributesAndTranspose:
    def test_allowed_attribute_on_instance(self):
        class Thing:
            L = 7

        env = {"classes": [Thing], "vars": {}, "whitelist": [], "attrs": ["L"]}
        result, _ = safe_eval("Thing().L", env)
        assert result == 7

    def test_unknown_attribute_is_rejected(self):
        class Thing:
            L = 7

        env = {"classes": [Thing], "vars": {}, "whitelist": [], "attrs": ["L"]}
        with pytest.raises(ValueError):
            safe_eval("Thing().X", env)

    def test_transpose_with_caret_t(self):
        result, _ = safe_eval("Matrix(2,2,[1,2,3,4])^T", parser_env())
        assert result == Matrix([[1, 3], [2, 4]])

    def test_transpose_with_double_star_t(self):
        result, _ = safe_eval("Matrix(2,2,[1,2,3,4])**T", parser_env())
        assert result == Matrix([[1, 3], [2, 4]])

    def test_direct_dot_t_is_not_in_whitelist(self):
        with pytest.raises(ValueError):
            safe_eval("Matrix(2,2,[1,2,3,4]).T", parser_env())

    def test_attribute_on_non_name_is_rejected(self):
        with pytest.raises(ValueError):
            safe_eval("Matrix(2,2,[1,2,3,4])().T", parser_env())


class TestForbiddenSyntax:
    @pytest.mark.parametrize(
        "code",
        [
            "2 < 3",
            "2 & 3",
            "2 | 3",
            "~2",
            "not 2",
            "+2",
            "lambda x: x",
            "[x for x in range(3)]",
            "{1, 2, 3}",
            "f'{1}'",
        ],
        ids=[
            "PARSER-SYNTAX-01",
            "PARSER-SYNTAX-02",
            "PARSER-SYNTAX-03",
            "PARSER-SYNTAX-04",
            "PARSER-SYNTAX-05",
            "PARSER-SYNTAX-06",
            "PARSER-SYNTAX-07",
            "PARSER-SYNTAX-08",
            "PARSER-SYNTAX-09",
            "PARSER-SYNTAX-10",
        ],
    )
    def test_forbidden_syntax_is_rejected(self, code):
        with pytest.raises(ValueError):
            safe_eval(code, parser_env())

    def test_malformed_syntax(self):
        with pytest.raises(SyntaxError):
            safe_eval("2+", parser_env())

    def test_empty_input_returns_none(self):
        result, _ = safe_eval("", parser_env())
        assert result is None


class TestParserUtilities:
    def test_construct_string_flattens_lists(self):
        assert construct_string(["a", ["b", "c"], "d"]) == "abcd"

    def test_ops_contains_expected_operations(self):
        names = {op.__name__ for op in OPS}
        assert {"Add", "Sub", "Mult", "Div", "Pow", "BitXor", "USub"} <= names

    def test_safe_eval_class_can_be_instantiated(self):
        evaluator = SafeEval(parser_env())
        assert evaluator.env is not None
