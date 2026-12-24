"""Utilidades para ejecutar la CLI y programas auxiliares de Math Utils."""

from __future__ import annotations

import builtins
import contextlib
import io
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]


class InputFeeder:
    """Sustituye a ``input`` y falla si el programa pide más entradas de las previstas."""

    def __init__(self, inputs: Iterable[str]):
        self._inputs = list(inputs)
        self.prompts: list[str] = []

    def __call__(self, prompt: str = "") -> str:
        self.prompts.append(prompt)
        if not self._inputs:
            raise AssertionError(
                "La CLI pidió más entradas de las que se le dieron. "
                f"Último prompt: {prompt!r}. "
                "Puede que el programa se haya quedado en un bucle o que falte una 'q'."
            )
        return self._inputs.pop(0)


@dataclass
class CliResult:
    stdout: str
    stderr: str
    result: object = None


def run_cli(func: Callable[[], object], inputs: Iterable[str]) -> CliResult:
    """Ejecuta una función interactiva con entradas simuladas y captura stdout/stderr."""
    feeder = InputFeeder(inputs)
    out = io.StringIO()
    err = io.StringIO()
    with patch.object(builtins, "input", feeder), contextlib.redirect_stdout(
        out
    ), contextlib.redirect_stderr(err):
        result = func()
    return CliResult(stdout=out.getvalue(), stderr=err.getvalue(), result=result)


def run_subprocess(
    code: str,
    inputs: Iterable[str] = (),
    *,
    timeout: float = 10.0,
) -> subprocess.CompletedProcess[str]:
    """Ejecuta código Python en un subproceso con stdin simulado y timeout."""
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    try:
        return subprocess.run(
            [sys.executable, "-c", code],
            input="\n".join(inputs) + ("\n" if inputs else ""),
            text=True,
            encoding="utf-8",
            capture_output=True,
            cwd=ROOT,
            env=env,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise AssertionError(
            f"El programa no terminó en {timeout} segundos. Entradas: {list(inputs)!r}"
        ) from exc


def compact(text: str) -> str:
    """Normaliza espacios para comparar salidas de consola."""
    return " ".join(text.split())
