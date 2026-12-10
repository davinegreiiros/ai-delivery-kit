#!/usr/bin/env python3
"""Hooks do harness (Claude Code): protege arquivos e formata o que o agente editou.

Recebe o JSON do hook na entrada padrão. Uso em .claude/settings.json:
    python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/guard.py" pre    # PreToolUse (Edit|Write|MultiEdit)
    python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/guard.py" post   # PostToolUse (Edit|Write|MultiEdit)

pre  - bloqueia (código 2) edição de arquivos gerados e de segredos, explicando o motivo.
post - formata o arquivo editado com o formatador da stack, se estiver instalado; nunca bloqueia
       e não imprime nada em caso de sucesso, para não gastar contexto.

Python 3.9+, somente biblioteca padrão.
"""
import fnmatch
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

GENERATED = ["*.g.dart", "*.freezed.dart", "*.gr.dart", "*.mocks.dart", "*.pb.dart",
             "*.pbenum.dart", "*.pbjson.dart", "*.gen.ts", "*.generated.*"]
SECRETS = [".env", ".env.*", "*.pem", "*.p12", "*.jks", "*.keystore", "key.properties",
           "*.mobileprovision", "service-account*.json"]
SECRET_OK = [".env.example", ".env.sample", ".env.template"]
PRETTIER_EXT = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte", ".css",
                ".scss", ".json", ".html", ".md"}


def matches(name: str, patterns: List[str]) -> bool:
    return any(fnmatch.fnmatch(name, p) for p in patterns)


def target(payload: dict) -> Optional[Path]:
    path = (payload.get("tool_input") or {}).get("file_path")
    return Path(path) if path else None


def pre(path: Path) -> int:
    name = path.name
    if matches(name, GENERATED):
        print(f"Bloqueado: {name} é gerado. Altere a origem e regenere "
              "(ex.: dart run build_runner build --delete-conflicting-outputs).", file=sys.stderr)
        return 2
    if matches(name, SECRETS) and name not in SECRET_OK:
        print(f"Bloqueado: {name} guarda segredos e não é editado por agentes. "
              "Use o arquivo .example e peça ao usuário para preencher o real.", file=sys.stderr)
        return 2
    return 0


def formatter(path: Path, project: Path) -> Optional[List[str]]:
    ext = path.suffix.lower()
    if ext == ".dart" and shutil.which("dart"):
        return ["dart", "format", str(path)]
    if ext in PRETTIER_EXT:
        local = project / "node_modules" / ".bin" / "prettier"
        if local.exists():
            return [str(local), "--write", "--log-level", "warn", str(path)]
    if ext in {".kt", ".kts"} and shutil.which("ktlint"):
        return ["ktlint", "-F", str(path)]
    if ext == ".swift" and shutil.which("swift-format"):
        return ["swift-format", "format", "-i", str(path)]
    if ext == ".py" and shutil.which("ruff"):
        return ["ruff", "format", "--quiet", str(path)]
    return None


def post(path: Path, project: Path) -> int:
    if not path.exists() or matches(path.name, GENERATED):
        return 0
    command = formatter(path, project)
    if command:
        try:
            subprocess.run(command, cwd=project, capture_output=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            pass  # formatação é conveniência: nunca bloqueia o agente
    return 0


def main(argv: List[str]) -> int:
    if len(argv) != 1 or argv[0] not in ("pre", "post"):
        print("uso: guard.py pre|post  (JSON do hook na entrada padrão)", file=sys.stderr)
        return 1
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    path = target(payload)
    if path is None:
        return 0
    project = Path(payload.get("cwd") or ".")
    if not path.is_absolute():
        path = project / path
    return pre(path) if argv[0] == "pre" else post(path, project)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
