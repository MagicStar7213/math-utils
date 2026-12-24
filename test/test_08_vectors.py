"""Tests de vectores y de su integración con la consola de geometría."""

from __future__ import annotations

import pytest
from sympy import pi, sqrt

from helpers.assertions import (
    assert_expr_equal,
    assert_no_traceback,
    assert_vector_equal,
)

from mathutils.geometry.vector import Vector
from mathutils.matrices.utils import Matrix


class TestVectorCreation:
    def test_three_dimensional_components(self):
        vector = Vector(1, 2, 3)
        assert vector.components == (1, 2, 3)

    def test_two_dimensional_components(self):
        vector = Vector(1, 2)
        assert vector.components == (1, 2)

    def test_string_representation(self):
        assert str(Vector(1, 2, 3)) == "(1, 2, 3)"

    def test_to_matrix(self):
        matrix = Vector(1, 2, 3).to_matrix()
        assert matrix.shape == (3, 1)
        assert tuple(matrix) == (1, 2, 3)


class TestVectorOperations:
    def test_dot_product(self):
        u = Vector(2, -1, 0)
        v = Vector(1, 1, -2)
        assert u * v == 1

    def test_dot_product_orthogonal(self):
        assert Vector(1, 0, 0) * Vector(0, 1, 0) == 0

    def test_cross_product(self):
        u = Vector(2, -1, 0)
        v = Vector(1, 1, -2)
        result = u**v
        assert_vector_equal(result, (2, 4, 3))

    def test_cross_product_basis_vectors(self):
        result = Vector(1, 0, 0) ** Vector(0, 1, 0)
        assert_vector_equal(result, (0, 0, 1))

    def test_scalar_multiplication_right(self):
        assert_vector_equal(Vector(1, 2, 3) * 2, (2, 4, 6))

    def test_scalar_multiplication_left(self):
        assert_vector_equal(2 * Vector(1, 2, 3), (2, 4, 6))

    def test_addition(self):
        assert_vector_equal(Vector(1, 2, 3) + Vector(4, 5, 6), (5, 7, 9))

    def test_subtraction(self):
        assert_vector_equal(Vector(1, 2, 3) - Vector(4, 5, 6), (-3, -3, -3))

    def test_division_by_scalar(self):
        assert_vector_equal(Vector(2, 4, 6) / 2, (1, 2, 3))

    def test_squared_vector_is_dot_product(self):
        assert Vector(2, -1, 0) ** 2 == 5

    def test_invalid_exponent(self):
        with pytest.raises(ValueError):
            Vector(2, -1, 0) ** 3

    def test_norm(self):
        assert_expr_equal(Vector(3, 4).norm(), 5)

    def test_norm_with_roots(self):
        assert_expr_equal(Vector(2, -1, 0).norm(), sqrt(5))

    def test_zero_vector_norm(self):
        assert_expr_equal(Vector(0, 0, 0).norm(), 0)

    def test_angle_between_orthogonal_vectors(self):
        result = Vector(1, 0, 0).angle_between(Vector(0, 1, 0))
        assert_expr_equal(result, pi / 2)

    def test_angle_between_equal_vectors(self):
        result = Vector(1, 0, 0).angle_between(Vector(1, 0, 0))
        assert_expr_equal(result, 0)


class TestMixedDimensions:
    def test_dot_product_two_and_three_dimensions(self):
        with pytest.raises(ValueError):
            Vector(1, 2, 3) * Vector(1, 2)

    def test_cross_product_in_two_dimensions(self):
        with pytest.raises(ValueError):
            Vector(1, 2) ** Vector(3, 4)

    def test_vector_inside_matrix_product(self):
        vector = Vector(1, 2, 3)
        matrix = Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
        result = matrix * vector
        assert result == Matrix([[1], [2], [3]])


class TestVectorCli:
    def test_dot_product_from_geometry_cli(self, geometry_cli):
        result = geometry_cli(["u=(2,-1,0)", "v=(1,1,-2)", "u*v", "q"])
        assert "1" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_cross_product_from_geometry_cli(self, geometry_cli):
        result = geometry_cli(["u=(2,-1,0)", "v=(1,1,-2)", "u^v", "q"])
        assert "2" in result.stdout
        assert "4" in result.stdout
        assert "3" in result.stdout

    def test_norm_from_geometry_cli(self, geometry_cli):
        result = geometry_cli(["||(3,4)||", "q"])
        assert "5" in result.stdout

    def test_absolute_value_norm_is_documented(self, geometry_cli):
        result = geometry_cli(["|(3,4)|", "q"])
        assert "5" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_ans_after_vector_operation(self, geometry_cli):
        result = geometry_cli(
            ["u=(1,2,0)", "v=(3,4,0)", "u*v", "ans*2", "q"]
        )
        assert "11" in result.stdout
        assert "22" in result.stdout

    def test_raw_vector_dot_product(self, geometry_cli):
        result = geometry_cli(["(2,-1,0)*(1,1,-2)", "q"])
        assert "1" in result.stdout

    def test_raw_vector_cross_product(self, geometry_cli):
        result = geometry_cli(["(2,-1,0)^(1,1,-2)", "q"])
        assert "2" in result.stdout
        assert "4" in result.stdout
        assert "3" in result.stdout
