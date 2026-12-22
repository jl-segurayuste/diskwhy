from __future__ import annotations

import os
import subprocess
from pathlib import Path

from diskwhy.fs import dir_size, human_size
from diskwhy.patterns import AMBIGUOUS_DIR_NAMES, RECLAIMABLE_DIR_NAMES
from diskwhy.plugin import CheckResult, Finding


def _has_tracked_files(path: Path) -> bool:
    """True si git tiene ficheros versionados dentro: entonces es código, no algo regenerable."""
    try:
        out = subprocess.run(
            # core.fsmonitor es un programa que elige el .git/config de la carpeta analizada: sin
            # anularlo, mirar un repo ajeno descargado ejecutaba su código
            ["git", "-c", "core.fsmonitor=false", "ls-files", "-z", "--", "."],
            cwd=path, capture_output=True, timeout=30, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return out.returncode == 0 and bool(out.stdout)


def _find_junk_dirs(root: Path):
    for dirpath, dirnames, _filenames in os.walk(root, followlinks=False):
        keep = []
        for name in dirnames:
            if name in AMBIGUOUS_DIR_NAMES and _has_tracked_files(Path(dirpath) / name):
                keep.append(name)   # carpeta de código: se recorre como cualquier otra
            elif name in RECLAIMABLE_DIR_NAMES:
                yield Path(dirpath) / name
                # no descender dentro -- evita contar cachés anidadas dos veces
            else:
                keep.append(name)
        dirnames[:] = keep


class ReclaimableDirsCheck:
    """Carpetas regenerables (node_modules, __pycache__, venvs, cachés de build...) -- seguro borrar y reinstalar/reconstruir cuando haga falta."""

    name = "reclaimable_dirs"

    def run(self, root: Path) -> CheckResult:
        findings: list[Finding] = []
        total = 0
        for junk_dir in _find_junk_dirs(root):
            size = dir_size(junk_dir)
            total += size
            findings.append(
                Finding(
                    severity="info",
                    title=f"{junk_dir.name} ({human_size(size)})",
                    detail="Regenerable -- seguro borrar y reinstalar/reconstruir cuando haga falta.",
                    path=str(junk_dir),
                    size_bytes=size,
                )
            )

        findings.sort(key=lambda f: f.size_bytes or 0, reverse=True)
        return CheckResult(
            check_name=self.name,
            summary=f"{len(findings)} carpeta(s) regenerables, {human_size(total)} recuperables en total.",
            findings=findings,
        )
