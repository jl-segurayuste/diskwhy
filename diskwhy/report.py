from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel

from diskwhy.fs import human_size
from diskwhy.plugin import SEVERITIES, CheckResult, Finding
from diskwhy.terminal import printable

_SEVERITY_ORDER = {sev: idx for idx, sev in enumerate(SEVERITIES)}


class Report(BaseModel):
    root: str
    results: list[CheckResult]

    def all_findings(self) -> list[tuple[str, Finding]]:
        return [(r.check_name, f) for r in self.results for f in r.findings]

    def worst_severity(self) -> str | None:
        sevs = [f.severity for _, f in self.all_findings()]
        if not sevs:
            return None
        return max(sevs, key=lambda s: _SEVERITY_ORDER[s])

    def total_reclaimable_bytes(self) -> int:
        # Por ruta: un venv huérfano sale en dos checks y contaba doble
        findings = [f for _, f in self.all_findings()]
        by_path = {f.path: f.size_bytes or 0 for f in findings if f.path}
        return sum(by_path.values()) + sum(f.size_bytes or 0 for f in findings if not f.path)

    def to_json(self) -> str:
        return self.model_dump_json(indent=2)

    def to_console(self) -> str:
        lines = [f"diskwhy — {self.root}", ""]
        for result in self.results:
            lines.append(f"── {result.check_name} " + "─" * max(0, 40 - len(result.check_name)))
            if result.error:
                lines.append(f"  ERROR: {result.summary}")
                lines.append("")
                continue
            lines.append(f"  {result.summary}")
            for f in result.findings:
                loc = f" ({f.path})" if f.path else ""
                label = f"[{f.severity.upper():<6}]"
                lines.append(f"  {label} {f.title}{loc}")
                if f.detail:
                    lines.append(f"           {f.detail}")
            lines.append("")

        total = len(self.all_findings())
        size = self.total_reclaimable_bytes()
        lines.append(f"Total: {total} hallazgo(s)." + (f" Recuperable: {human_size(size)}." if size else ""))
        return "\n".join(printable(line) for line in lines)


def build_report(root: Path, results: list[CheckResult]) -> Report:
    return Report(root=str(root), results=results)


def write_json(report: Report) -> str:
    return json.dumps(json.loads(report.to_json()), ensure_ascii=False, indent=2)
