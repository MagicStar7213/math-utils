"""Tests de definición y parseo de entidades geométricas."""

from __future__ import annotations

import pytest
from sympy import Equality, Line3D, Point3D, parse_expr

from mathutils.geometry.geometry import (
    VPlane,
    get_plane,
    length,
    parse_equations,
    process_geometry,
    str_to_list,
)

from helpers.envs import geometry_env


class TestPoints:
    def test_define_three_dimensional_point(self):
        env = geometry_env()
        processed, env = process_geometry("P(0,2,1)", env)
        assert processed is None
        assert env["vars"]["P"] == Point3D(0, 2, 1)

    def test_define_two_dimensional_point(self):
        env = geometry_env()
        _, env = process_geometry("P(1,2)", env)
        assert env["vars"]["P"] == Point3D(1, 2)

    def test_define_point_with_negative_coordinates(self):
        env = geometry_env()
        processed, env = process_geometry("P(-1,-2,-3)", env)
        assert processed is None
        assert env["vars"]["P"] == Point3D(-1, -2, -3)

    def test_define_point_with_multi_digit_coordinates(self):
        env = geometry_env()
        processed, env = process_geometry("P(10,20,30)", env)
        assert processed is None
        assert env["vars"]["P"] == Point3D(10, 20, 30)

    def test_define_point_with_spaces(self):
        env = geometry_env()
        processed, env = process_geometry("P(0, 2, 1)", env)
        assert processed is None
        assert env["vars"]["P"] == Point3D(0, 2, 1)

    def test_define_point_with_lowercase_name(self, geometry_cli):
        result = geometry_cli(['p(0,2,1)', 'q'])
        assert 'error' in result.stdout.lower()

    def test_redefine_point(self):
        env = geometry_env()
        _, env = process_geometry("P(0,2,1)", env)
        _, env = process_geometry("P(1,1,1)", env)
        assert env["vars"]["P"] == Point3D(1, 1, 1)

    def test_two_points_in_one_expression(self):
        env = geometry_env()
        processed, _ = process_geometry("P(0,2,1),Q(1,1,1)", env)
        assert processed is None


class TestPlanes:
    def test_define_plane_with_three_coefficients(self):
        env = geometry_env()
        processed, env = process_geometry("pi: -2x+y-z=0", env)
        assert processed is None
        plane = env["vars"]["pi"]
        assert isinstance(plane, VPlane)
        assert tuple(plane.normal_vector) == (-2, 1, -1)
        assert plane.p1 == Point3D(0, 0, 0)

    def test_define_plane_with_two_coefficients(self):
        env = geometry_env()
        _, env = process_geometry("pi: 2x+3y=6", env)
        plane = env["vars"]["pi"]
        assert tuple(plane.normal_vector) == (2, 3, 0)
        assert plane.p1 == Point3D(0, 2, 0)

    def test_define_plane_with_one_coefficient(self):
        env = geometry_env()
        _, env = process_geometry("pi: x=1", env)
        plane = env["vars"]["pi"]
        assert tuple(plane.normal_vector) == (1, 0, 0)
        assert plane.p1 == Point3D(1, 0, 0)

    def test_define_plane_z_equal_zero(self):
        env = geometry_env()
        _, env = process_geometry("pi: z=0", env)
        assert tuple(env["vars"]["pi"].normal_vector) == (0, 0, 1)

    def test_define_plane_with_constant_on_right(self):
        env = geometry_env()
        _, env = process_geometry("pi: x+y+z=1", env)
        assert tuple(env["vars"]["pi"].normal_vector) == (1, 1, 1)


class TestLines:
    def test_define_line_with_two_equations(self):
        env = geometry_env()
        processed, env = process_geometry("r: 3x-y+z-1=0,y+z=-2", env)
        assert processed is None
        assert isinstance(env["vars"]["r"], Line3D)

    def test_line_direction_is_cross_product_of_normals(self):
        env = geometry_env()
        _, env = process_geometry("r: x=0,y=0", env)
        line = env["vars"]["r"]
        assert isinstance(line, Line3D)
        assert tuple(line.direction_ratio) == (0, 0, 1)

    def test_parallel_planes_do_not_define_a_line(self):
        env = geometry_env()
        processed, env = process_geometry("r: z=0,z=1", env)
        assert processed is None
        assert "r" not in env["vars"]

    def test_more_than_two_equations_is_rejected(self):
        env = geometry_env()
        processed, env = process_geometry("r: x=0,y=0,z=0", env)
        assert processed is None
        assert "r" not in env["vars"]

    def test_single_equation_is_a_plane(self):
        env = geometry_env()
        _, env = process_geometry("r: x=0", env)
        assert isinstance(env["vars"]["r"], VPlane)


class TestReferences:
    def test_undefined_variable_in_operation(self):
        env = geometry_env()
        processed, _ = process_geometry("d r,pi", env)
        assert processed is None

    def test_variable_then_use(self):
        env = geometry_env()
        _, env = process_geometry("pi: z=0", env)
        processed, _ = process_geometry("d(pi,pi)", env)
        assert processed is not None


class TestGeometryUtilities:
    def test_str_to_list_plane(self):
        result = str_to_list("pi: -2x+y-z=0")
        assert result[0] == "pi"
        assert result[1] == "="
        assert isinstance(result[2], list)

    def test_str_to_list_point(self):
        assert str_to_list("P(0,2,1)") == ["P", ["0", "2", "1"]]

    def test_get_plane(self):
        plane = get_plane(Equality(parse_expr("-2*x+y-z"), 0))
        assert tuple(plane.normal_vector) == (-2, 1, -1)

    def test_parse_equations_plane(self):
        env = geometry_env()
        result = parse_equations(str_to_list("pi: -2x+y-z=0"), env)
        assert "VPlane" in result[-1]

    def test_parse_equations_line(self):
        env = geometry_env()
        result = parse_equations(str_to_list("r: x=0,y=0"), env)
        assert "Line3D" in result[-1]

    def test_parse_equations_more_than_two(self):
        env = geometry_env()
        with pytest.raises(ValueError):
            parse_equations(str_to_list("r: x=0,y=0,z=0"), env)

    def test_length_of_vector(self):
        env = geometry_env()
        result, _ = length("||(3,4)||", env)
        assert result == "5"

    def test_length_of_non_vector(self):
        env = geometry_env()
        result, _ = length("1", env)
        assert result == ""


class TestStoredObjectDisplay:
    def test_showing_a_stored_point_terminates(self, subprocess_run):
        code = "from mathutils.geometry.main import main\nmain()"
        result = subprocess_run(code, ["P(0,2,1)", "P", "q"], timeout=10)
        assert result.returncode == 0
        assert "P(0, 2, 1)" in result.stdout
