"""Tests de resolución de sistemas de ecuaciones lineales."""

from __future__ import annotations

from helpers.assertions import assert_no_traceback, assert_output_contains


class TestSolvableSystems:
    def test_readme_three_by_three_system(self, matrix_cli):
        result = matrix_cli(
            ["solve 2x+y-z=3,x-y+4z=2,4x-y+z=0", "q"]
        )
        assert_output_contains(
            result.stdout,
            "Soluciones:",
            "x: 1/2",
            "y: 19/6",
            "z: 7/6",
        )
        assert_no_traceback(result.stdout, result.stderr)

    def test_two_by_two_system(self, matrix_cli):
        result = matrix_cli(["solve x+y=3,x-y=1", "q"])
        assert_output_contains(result.stdout, "x: 2", "y: 1")

    def test_equation_equal_to_zero_can_be_omitted(self, matrix_cli):
        result = matrix_cli(
            ["solve x+y+z,x-y+2z=1,2x+y-z=2", "q"]
        )
        assert_output_contains(result.stdout, "x: 8/7", "y: -5/7", "z: -3/7")

    def test_spaces_are_accepted(self, matrix_cli):
        result = matrix_cli(["solve x + y = 3, x - y = 1", "q"])
        assert_output_contains(result.stdout, "x: 2", "y: 1")

    def test_fractional_coefficients(self, matrix_cli):
        result = matrix_cli(["solve x/2+y=1,x-y=0", "q"])
        assert_output_contains(result.stdout, "x: 2/3", "y: 2/3")


class TestSystemEdgeCases:
    def test_inconsistent_system(self, matrix_cli):
        result = matrix_cli(["solve x+y=1,x+y=2", "q"])
        assert_output_contains(result.stdout, "Soluciones:", "[]")
        assert_no_traceback(result.stdout, result.stderr)

    def test_underdetermined_system(self, matrix_cli):
        result = matrix_cli(["solve x+y=1", "q"])
        assert_output_contains(result.stdout, "x: 1 - y")

    def test_non_linear_system(self, matrix_cli):
        result = matrix_cli(["solve x*y=1,x+y=2", "q"])
        assert "Soluciones:" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_overdetermined_consistent_system(self, matrix_cli):
        result = matrix_cli(["solve x+y=2,2x+2y=4,x-y=0", "q"])
        assert_output_contains(result.stdout, "x: 1", "y: 1")

    def test_solve_without_arguments(self, matrix_cli):
        result = matrix_cli(["solve", "q"])
        assert "ERROR" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_malformed_system(self, subprocess_run):
        code = "from mathutils.matrices.main import matrices\nmatrices()"
        result = subprocess_run(code, ["solve x+=1,y=2", "q"])
        assert "ERROR" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_system_with_three_equations_and_two_unknowns(self, matrix_cli):
        result = matrix_cli(["solve x+y=2,x-y=0,x+2y=3", "q"])
        assert "Soluciones:" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)
