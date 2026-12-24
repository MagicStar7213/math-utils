"""Tests de posiciones relativas entre puntos, rectas y planos."""

from __future__ import annotations

import pytest
from sympy import Line3D, Point3D

from mathutils.geometry.geometry import VPlane
from mathutils.geometry.operations import rel_pos
from mathutils.geometry.vector import Vector


def plane(point, normal):
    return VPlane(Point3D(*point), Vector(*normal))


class TestPoints:
    def test_two_points_are_collinear(self):
        assert rel_pos(Point3D(0, 0, 0), Point3D(1, 0, 0)) == "alineados"

    def test_three_collinear_points(self):
        assert (
            rel_pos(Point3D(0, 0, 0), Point3D(1, 1, 1), Point3D(2, 2, 2))
            == "alineados"
        )

    def test_three_non_collinear_points_are_coplanar(self):
        assert (
            rel_pos(Point3D(0, 0, 0), Point3D(1, 0, 0), Point3D(0, 1, 0))
            == "coplanarios"
        )

    def test_four_non_coplanar_points(self):
        assert (
            rel_pos(
                Point3D(0, 0, 0),
                Point3D(1, 0, 0),
                Point3D(0, 1, 0),
                Point3D(0, 0, 1),
            )
            == "ni alineados ni coplanarios"
        )

    def test_duplicate_points(self):
        assert (
            rel_pos(Point3D(0, 0, 0), Point3D(0, 0, 0)) == "alineados"
        )


class TestPointWithLineOrPlane:
    def test_point_in_line(self):
        line = Line3D(Point3D(0, 0, 0), direction_ratio=[1, 0, 0])
        assert rel_pos(Point3D(0, 0, 0), line) == "contenido"

    def test_point_not_in_line(self):
        line = Line3D(Point3D(0, 0, 0), direction_ratio=[1, 0, 0])
        assert rel_pos(Point3D(0, 1, 0), line) == "no contenido"

    def test_point_in_plane(self):
        p = plane((0, 0, 0), (0, 0, 1))
        assert rel_pos(Point3D(0, 0, 0), p) == "contenido"

    def test_point_not_in_plane(self):
        p = plane((0, 0, 0), (0, 0, 1))
        assert rel_pos(Point3D(0, 0, 1), p) == "no contenido"


class TestLineRelations:
    def test_parallel_lines(self):
        r1 = Line3D(Point3D(0, 0, 0), direction_ratio=[1, 0, 0])
        r2 = Line3D(Point3D(0, 1, 0), direction_ratio=[1, 0, 0])
        assert rel_pos(r1, r2) == "paralelas"

    def test_coincident_lines(self):
        r1 = Line3D(Point3D(0, 0, 0), direction_ratio=[1, 0, 0])
        r2 = Line3D(Point3D(1, 0, 0), direction_ratio=[1, 0, 0])
        assert rel_pos(r1, r2) == "coincidentes"

    def test_secant_lines(self):
        r1 = Line3D(Point3D(0, 0, 0), direction_ratio=[1, 0, 0])
        r2 = Line3D(Point3D(0, 0, 0), direction_ratio=[0, 1, 0])
        assert rel_pos(r1, r2) == "secantes"

    def test_skew_lines(self):
        r1 = Line3D(Point3D(0, 0, 0), direction_ratio=[1, 0, 0])
        r2 = Line3D(Point3D(0, 0, 1), direction_ratio=[0, 1, 0])
        assert rel_pos(r1, r2) == "se cruzan"

    def test_more_than_two_lines_is_rejected(self):
        r1 = Line3D(Point3D(0, 0, 0), direction_ratio=[1, 0, 0])
        r2 = Line3D(Point3D(0, 1, 0), direction_ratio=[1, 0, 0])
        r3 = Line3D(Point3D(0, 2, 0), direction_ratio=[1, 0, 0])
        with pytest.raises(ValueError):
            rel_pos(r1, r2, r3)


class TestLinePlaneRelations:
    def test_line_contained_in_plane(self):
        line = Line3D(Point3D(0, 0, 0), direction_ratio=[1, 0, 0])
        p = plane((0, 0, 0), (0, 0, 1))
        assert rel_pos(line, p) == "coincidentes"

    def test_line_parallel_to_plane(self):
        line = Line3D(Point3D(0, 0, 1), direction_ratio=[1, 0, 0])
        p = plane((0, 0, 0), (0, 0, 1))
        assert rel_pos(line, p) == "paralelos"

    def test_line_secant_to_plane(self):
        line = Line3D(Point3D(0, 0, 0), direction_ratio=[0, 0, 1])
        p = plane((0, 0, 0), (0, 0, 1))
        assert rel_pos(line, p) == "secantes"


class TestTwoPlanes:
    def test_coincident_planes(self):
        p1 = plane((0, 0, 0), (0, 0, 1))
        p2 = plane((0, 0, 0), (0, 0, 1))
        assert rel_pos(p1, p2) == "coincidentes"

    def test_parallel_planes(self):
        p1 = plane((0, 0, 1), (0, 0, 1))
        p2 = plane((0, 0, 2), (0, 0, 1))
        assert rel_pos(p1, p2) == "paralelos"

    def test_secant_planes(self):
        p1 = plane((0, 0, 0), (0, 0, 1))
        p2 = plane((0, 0, 0), (1, 0, 0))
        assert rel_pos(p1, p2) == "secantes"


class TestThreePlanes:
    @pytest.mark.parametrize(
        "planes, expected",
        [
            (
                [((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0)), ((0, 0, 0), (0, 0, 1))],
                "todos secantes en un punto (S.C.D)",
            ),
            (
                [((0, 0, 0), (1, 0, 0)), ((1, 0, 0), (1, 0, 0)), ((2, 0, 0), (1, 0, 0))],
                "3 paralelos entre sí",
            ),
            (
                [((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (1, 0, 0)), ((1, 0, 0), (1, 0, 0))],
                "2 coincidentes y uno paralelo",
            ),
            (
                [((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0))],
                "2 coincidentes y uno secante",
            ),
            (
                [((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (1, 0, 0))],
                "coincidentes",
            ),
            (
                [((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0)), ((0, 0, 0), (1, 1, 0))],
                "todos secantes en una recta",
            ),
            (
                [((0, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0)), ((1, 0, 0), (1, 1, 0))],
                "3 planos secantes 2 a 2",
            ),
            (
                [((0, 0, 0), (1, 0, 0)), ((1, 0, 0), (1, 0, 0)), ((0, 0, 0), (0, 1, 0))],
                "2 paralelos y uno secante",
            ),
        ],
        ids=[f"GEO-3PLANES-{i:02d}" for i in range(1, 9)],
    )
    def test_eight_positions(self, planes, expected):
        p1, p2, p3 = [plane(point, normal) for point, normal in planes]
        assert rel_pos(p1, p2, p3) == expected

    def test_more_than_three_planes_is_rejected(self):
        p = plane((0, 0, 0), (0, 0, 1))
        with pytest.raises(ValueError):
            rel_pos(p, p, p, p)


class TestRelPosCli:
    def test_point_plane_relation(self, geometry_cli):
        result = geometry_cli(["P(0,0,0)", "pi: z=0", "relpos P,pi", "q"])
        assert "contenido" in result.stdout
        assert "Traceback" not in result.stdout

    def test_line_plane_relation(self, geometry_cli):
        result = geometry_cli(
            ["r: x=0,y=0", "pi: z=0", "relpos r,pi", "q"]
        )
        assert "secantes" in result.stdout
        assert "Traceback" not in result.stdout

    def test_two_planes_relation(self, geometry_cli):
        result = geometry_cli(
            ["pi: z=1", "sigma: z=2", "relpos pi,sigma", "q"]
        )
        assert "paralelos" in result.stdout

    def test_more_than_three_planes_reports_error(self, geometry_cli):
        result = geometry_cli(
            ["pi: z=0", "sigma: x=0", "tau: y=0", "relpos pi,sigma,tau,pi", "q"]
        )
        assert "Valor" in result.stdout or "Value" in result.stdout or "error" in result.stdout.lower()
