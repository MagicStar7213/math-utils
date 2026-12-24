"""Tests de distancias, ángulos y puntos simétricos."""

from __future__ import annotations

import pytest
from sympy import N, Integer, Point3D, Rational, pi, pretty, sqrt

from helpers.assertions import assert_no_traceback
from helpers.envs import geometry_env
from mathutils.geometry.geometry import angle, distance, length, process_geometry, sim
from mathutils.geometry.operations import sym_point


def point_from(text):
    if isinstance(text, Point3D):
        return text
    return eval(text, {"Point3D": Point3D, "Integer": Integer, "Rational": Rational})


def define_all(env):
    for raw in ("P(0,2,1)", "pi: -2x+y-z=0", "r: x=0,y=0", "s: z=1"):
        _, env = process_geometry(raw, env)
    return env


class TestDistances:
    def test_point_to_plane(self):
        env = define_all(geometry_env())
        result, _ = distance("P,pi", env)
        assert str(sqrt(6)/6) in result

    def test_point_to_line(self):
        env = define_all(geometry_env())
        result, _ = distance("P,r", env)
        assert result == "2"

    def test_line_to_plane_intersecting(self):
        env = define_all(geometry_env())
        result, _ = distance("r,pi", env)
        assert result == "0"

    def test_parallel_planes_distance(self):
        env = geometry_env()
        _, env = process_geometry("pi: z=0", env)
        _, env = process_geometry("s: z=1", env)
        result, _ = distance("pi,s", env)
        assert result == "1"

    def test_integer_distance_is_not_duplicated(self):
        env = define_all(geometry_env())
        result, _ = distance("P,r", env)
        assert "(" not in result

    def test_distance_between_identical_points(self):
        env = geometry_env()
        _, env = process_geometry("P(0,0,0)", env)
        _, env = process_geometry("Q(0,0,0)", env)
        result, _ = distance("P,Q", env)
        assert result == "0"


class TestAngles:
    def test_angle_between_vectors(self):
        env = geometry_env()
        result, _ = angle("(1,0,0),(0,1,0)", env)
        assert result == str(pi/2)

    def test_angle_between_parallel_vectors(self):
        env = geometry_env()
        result, _ = angle("(1,0,0),(2,0,0)", env)
        assert result in ("0", "0.0") or float(result) == pytest.approx(0)

    def test_angle_between_planes(self):
        env = define_all(geometry_env())
        result, _ = angle("pi,s", env)
        assert float(result) == pytest.approx(1.99133066207886, rel=1e-9)

    def test_angle_between_line_and_plane(self):
        env = define_all(geometry_env())
        result, _ = angle("r,pi", env)
        assert result == "5.86265097189562"

    def test_angle_between_lines(self):
        env = geometry_env()
        _, env = process_geometry("r: x=0,y=0", env)
        _, env = process_geometry("s: y=0,z=0", env)
        result, _ = angle("r,s", env)
        assert result == "pi/2"


class TestSymmetricPoints:
    def test_symmetric_point_with_respect_to_plane(self):
        p = Point3D(0, 2, 1)
        plane = process_geometry("pi: -2x+y-z=0", geometry_env())[1]["vars"]["pi"]
        result = point_from(sym_point(p, plane))
        assert result == Point3D(Rational(2, 3), Rational(5, 3), Rational(4, 3))

    def test_symmetric_point_with_respect_to_line(self):
        p = Point3D(0, 2, 1)
        line = process_geometry("r: x=0,y=0", geometry_env())[1]["vars"]["r"]
        result = point_from(sym_point(p, line))
        assert result == Point3D(0, -2, 1)

    def test_sim_with_plane(self):
        env = define_all(geometry_env())
        result, _ = sim("P,pi", env)
        assert point_from(result) == Point3D(Rational(2, 3), Rational(5, 3), Rational(4, 3))

    def test_sim_with_line(self):
        env = define_all(geometry_env())
        result, _ = sim("P,r", env)
        assert point_from(result) == Point3D(0, -2, 1)


class TestLength:
    def test_length_of_raw_vector(self):
        env = geometry_env()
        result, _ = length("||(3,4)||", env)
        assert result == "5"

    def test_length_of_variable(self):
        env = geometry_env()
        _, env = process_geometry("u=(3,4)", env)
        result, _ = length("||u||", env)
        assert result == "5"

    def test_length_of_non_vector(self):
        env = geometry_env()
        result, _ = length("1", env)
        assert result == ""


class TestMetricsCli:
    def test_distance_from_cli(self, geometry_cli):
        result = geometry_cli(
            ["P(0,2,1)", "pi: -2x+y-z=0", "d P,pi", "q"]
        )
        assert pretty(sqrt(6)/6) in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_angle_between_vectors_from_cli(self, geometry_cli):
        result = geometry_cli(["< (1,0,0),(0,1,0)", "q"])
        assert pretty(pi/2) in result.stdout or str(N(pi/2)) in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_symmetric_point_from_cli(self, geometry_cli):
        result = geometry_cli(
            ["P(0,2,1)", "pi: -2x+y-z=0", "sim P,pi", "q"]
        )
        assert "2/3" in result.stdout or "0.666" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)
