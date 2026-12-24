"""Fixtures comunes. No se modifica el formato de salida de pytest."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

TEST_DIR = Path(__file__).resolve().parent
ROOT = TEST_DIR.parent
for path in (str(ROOT), str(TEST_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

from helpers.cli import run_cli, run_subprocess  # noqa: E402


@pytest.fixture
def matrix_environment():
    from helpers.envs import matrix_env

    return matrix_env()


@pytest.fixture
def geometry_environment():
    from helpers.envs import geometry_env

    return geometry_env()


@pytest.fixture
def matrix_cli():
    from mathutils.matrices.main import matrices

    return lambda inputs: run_cli(matrices, inputs)


@pytest.fixture
def geometry_cli():
    from mathutils.geometry.main import main

    return lambda inputs: run_cli(main, inputs)


@pytest.fixture
def main_cli():
    from mathutils.main import main

    return lambda inputs: run_cli(main, inputs)


@pytest.fixture
def subprocess_run():
    return run_subprocess
