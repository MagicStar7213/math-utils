"""Tests del codificador y decodificador de mensajes."""

from __future__ import annotations

import re

import pytest

from helpers.cli import run_cli
from helpers.assertions import assert_no_traceback

from mathutils.matrices.codec import Main, decode, encode
from mathutils.matrices.utils import Matrix

ENCODING_MATRIX = Matrix([[1, 1, 0], [0, 2, 2], [3, 0, 3]])


def numbers(text: str) -> list[int]:
    return [int(n) for n in re.findall(r"-?\d+", text)]


class TestEncode:
    def test_readme_example(self):
        result = run_cli(lambda: encode(ENCODING_MATRIX), ["I LOVE MATH", "n"])
        assert numbers(result.stdout) == [
            9, 37, 13,
            24, 54, 28,
            63, 60, 3,
            28, 0, 0,
            16, 0, 0,
            60, 0, 0,
        ]
        assert_no_traceback(result.stdout, result.stderr)

    def test_lowercase_message(self):
        result = run_cli(lambda: encode(ENCODING_MATRIX), ["i love math", "n"])
        assert numbers(result.stdout) == [
            9, 37, 13,
            24, 54, 28,
            63, 60, 3,
            28, 0, 0,
            16, 0, 0,
            60, 0, 0,
        ]

    def test_padding_one_block(self):
        result = run_cli(lambda: encode(ENCODING_MATRIX), ["AB", "n"])
        # El bloque se rellena con ceros, se coloca en columna y se multiplica
        # por la matriz de codificación.
        assert numbers(result.stdout) == [3, 0, 0, 4, 0, 0, 3, 0, 0]

    def test_exact_block_without_padding(self):
        result = run_cli(lambda: encode(ENCODING_MATRIX), ["ABCDEFGHI", "n"])
        assert numbers(result.stdout)[-1] != 0

    def test_two_blocks(self):
        result = run_cli(lambda: encode(ENCODING_MATRIX), ["ABCDEFGHIJ", "n"])
        assert len(numbers(result.stdout)) == 18

    def test_keep_encoding_matrix(self):
        result = run_cli(lambda: encode(ENCODING_MATRIX), ["AB", "y"])
        assert result.result == ENCODING_MATRIX

    def test_do_not_keep_encoding_matrix(self):
        result = run_cli(lambda: encode(ENCODING_MATRIX), ["AB", "n"])
        assert result.result is None

    def test_invalid_character_raises_value_error(self):
        with pytest.raises(ValueError):
            run_cli(lambda: encode(ENCODING_MATRIX), ["HELLO!", "n"])

    def test_mixed_case_raises_value_error(self):
        with pytest.raises(ValueError):
            run_cli(lambda: encode(ENCODING_MATRIX), ["Hello", "n"])

    def test_non_square_matrix_exits(self, subprocess_run):
        code = (
            "from mathutils.matrices.codec import encode\n"
            "from mathutils.matrices.utils import Matrix\n"
            "encode(Matrix([[1,2,3],[4,5,6]]))"
        )
        result = subprocess_run(code, ["HELLO", "n"])
        assert result.returncode == 1
        assert "not square" in result.stdout

    def test_singular_matrix_exits(self, subprocess_run):
        code = (
            "from mathutils.matrices.codec import encode\n"
            "from mathutils.matrices.utils import Matrix\n"
            "encode(Matrix([[1,1],[1,1]]))"
        )
        result = subprocess_run(code, ["HELLO", "n"])
        assert result.returncode == 1
        assert "determinant" in result.stdout.lower()


class TestDecode:
    def test_readme_example(self):
        result = run_cli(
            lambda: decode(ENCODING_MATRIX),
            ["3(9 37 13 24 54 28 63 60 3) 3(28 0 0 16 0 0 60 0 0)", "n"],
        )
        assert "I LOVE MATH" in result.stdout
        assert_no_traceback(result.stdout, result.stderr)

    def test_single_one_by_one_matrix(self):
        result = run_cli(lambda: decode(Matrix([[1]])), ["1(5)", "n"])
        assert "E" in result.stdout

    def test_two_one_by_one_matrices(self):
        result = run_cli(lambda: decode(Matrix([[1]])), ["1(5) 1(6)", "n"])
        assert "EF" in result.stdout

    def test_keep_encoding_matrix(self):
        result = run_cli(lambda: decode(Matrix([[1]])), ["1(5)", "y"])
        assert result.result == Matrix([[1]])

    def test_do_not_keep_encoding_matrix(self):
        result = run_cli(lambda: decode(Matrix([[1]])), ["1(5)", "n"])
        assert result.result is None

    def test_invalid_message_matrix(self):
        result = run_cli(lambda: decode(ENCODING_MATRIX), ["basura", "n"])
        assert result.result is None
        assert result.stdout == "\n"

    def test_out_of_range_character_raises_index_error(self):
        with pytest.raises(IndexError):
            run_cli(lambda: decode(Matrix([[1]])), ["1(100)", "n"])


class TestCodecMenu:
    def test_exit(self):
        result = run_cli(lambda: Main().app(), ["q"])
        assert "Exiting..." in result.stdout

    def test_invalid_option_then_exit(self):
        result = run_cli(lambda: Main().app(), ["x", "q"])
        assert "Option not found" in result.stdout
        assert "Exiting..." in result.stdout

    def test_encode_then_exit(self):
        result = run_cli(
            lambda: Main().app(),
            ["e", "I LOVE MATH", "3(1 1 0 0 2 2 3 0 3)", "n", "n", "q"],
        )
        assert "ENCODE" in result.stdout
        assert "Exiting..." in result.stdout
