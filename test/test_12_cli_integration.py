"""Tests de flujos completos de la consola y aislamiento de estado."""

from __future__ import annotations

from helpers.assertions import assert_no_traceback, assert_output_contains


class TestMainMenu:
    def test_quit_immediately(self, main_cli):
        result = main_cli(["q"])
        assert "__  __" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_enter_geometry_and_quit(self, main_cli):
        result = main_cli(["g", "q", "q"])
        assert_no_traceback(result.stdout, result.stderr)

    def test_enter_algebra_and_quit(self, main_cli):
        result = main_cli(["a", "q", "q"])
        assert_no_traceback(result.stdout, result.stderr)

    def test_invalid_option_does_not_crash(self, main_cli):
        result = main_cli(["x", "q"])
        assert_no_traceback(result.stdout, result.stderr)

    def test_go_through_both_modules(self, main_cli):
        result = main_cli(["g", "q", "a", "q", "q"])
        assert_no_traceback(result.stdout, result.stderr)


class TestMatricesCli:
    def test_arithmetic_and_ans(self, matrix_cli):
        result = matrix_cli(["2+3", "ans*2", "q"])
        assert_output_contains(result.stdout, "5", "10")
        assert_no_traceback(result.stdout, result.stderr)

    def test_assignment_and_operation(self, matrix_cli):
        result = matrix_cli(
            ["A=2(1 2 3 4)", "B=2(5 6 7 8)", "A*B", "q"]
        )
        assert_output_contains(result.stdout, "19", "22", "43", "50")

    def test_empty_line_is_ignored(self, matrix_cli):
        result = matrix_cli(["", "2+3", "q"])
        assert "5" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_symbols_command(self, matrix_cli):
        result = matrix_cli(
            ["syms x y", "2x3(-1 3 -x 0 3y+4 2)", "q"]
        )
        assert "3⋅y" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_codec_entry_and_exit(self, matrix_cli):
        result = matrix_cli(["codec", "q", "q"])
        assert "Exiting..." in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_dimension_error_is_reported(self, matrix_cli):
        result = matrix_cli(
            ["2(1 2 3 4)+3(1 2 3 4 5 6 7 8 9)", "q"]
        )
        assert "ERROR" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_quit_from_matrices(self, matrix_cli):
        result = matrix_cli(["q"])
        assert_no_traceback(result.stdout, result.stderr)

    def test_combined_user_workflow(self, matrix_cli):
        result = matrix_cli(
            [
                "syms x z",
                "x=2",
                "z=1",
                "M=2x3(1 2 3 3*x 4 4*z^3)",
                "2*(x+z)*M",
                "2*(x+z)*M+O2x3",
                "q",
            ]
        )
        assert_output_contains(result.stdout, "6", "12", "18", "36", "24")
        assert_no_traceback(result.stdout, result.stderr)


class TestGeometryCli:
    def test_blank_line_is_ignored(self, geometry_cli):
        result = geometry_cli(["", "q"])
        assert_no_traceback(result.stdout, result.stderr)

    def test_unknown_command_reports_error(self, geometry_cli):
        result = geometry_cli(["foo", "q"])
        assert "error" in result.stdout.lower()
        assert_no_traceback(result.stdout, result.stderr)

    def test_symbols_command(self, geometry_cli):
        result = geometry_cli(["syms x", "q"])
        assert_no_traceback(result.stdout, result.stderr)

    def test_define_and_use_plane(self, geometry_cli):
        result = geometry_cli(
            ["P(0,2,1)", "pi: -2x+y-z=0", "d P,pi", "q"]
        )
        assert_no_traceback(result.stdout, result.stderr)

    def test_state_does_not_leak_between_sessions(self, geometry_cli):
        first = geometry_cli(["P(0,2,1)", "q"])
        second = geometry_cli(["P", "q"])
        assert "Name error" in second.stdout or "error" in second.stdout.lower()
        assert_no_traceback(first.stdout, first.stderr)
        assert_no_traceback(second.stdout, second.stderr)

    def test_exit_from_geometry(self, geometry_cli):
        result = geometry_cli(["q"])
        assert_no_traceback(result.stdout, result.stderr)


class TestSubprocessCli:
    def test_main_entrypoint_quits(self, subprocess_run):
        code = "from mathutils.main import main\nmain()"
        result = subprocess_run(code, ["q"])
        assert result.returncode == 0
        assert "__  __" in result.stdout

    def test_root_script_quits(self, subprocess_run):
        code = "import runpy\nrunpy.run_path('main.py', run_name='__main__')"
        result = subprocess_run(code, ["q"])
        assert result.returncode == 0
        assert "__  __" in result.stdout

    def test_geometry_stored_object_does_not_hang(self, subprocess_run):
        code = "from mathutils.geometry.main import main\nmain()"
        result = subprocess_run(code, ["P(0,2,1)", "P", "q"], timeout=7)
        assert result.returncode == 0
