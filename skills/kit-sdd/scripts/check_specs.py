#!/usr/bin/env python3
"""Valida a rastreabilidade de uma ou mais pastas specs/<ID>/.

Uso:
    python3 check_specs.py specs/ABC-123 [specs/ABC-124 ...]
    python3 check_specs.py --all specs

Formatos aceitos:
- completo: spec.md + plan.md + tasks.md (impact.md opcional);
- enxuto: só spec.md, com as seções "## Plano", "## Tarefas" e "## Evidências" dentro dele;
- migração: spec.md + migration.md, com os lotes como tarefas na seção "## Lotes";
- modo rápido: só tasks.md.

Regras:
- Modo rápido: pasta com somente tasks.md é aceita.
- spec.md precisa de "Status:" e de pelo menos um critério CA-n.
- Tarefa marcada [x] exige spec com Status APROVADA.
- Spec APROVADA não pode ter perguntas abertas.
- Com plan.md, cada CA-n da spec deve aparecer no plano.
- Com todas as tarefas concluídas, cada CA-n deve ter evidência preenchida (tabela de evidências;
  na migração, citado em um lote concluído).

Sai com código 1 se houver erro; avisos não falham.
"""
import argparse
import re
import sys
from pathlib import Path
from typing import List, Set, Tuple

CA_RE = re.compile(r"\bCA-\d+\b")
STATUS_RE = re.compile(r"^Status:\s*(\S+)", re.MULTILINE)
TASK_RE = re.compile(r"^\s*-\s*\[( |x|X)\]", re.MULTILINE)
EMPTY_QUESTION = {"", "(nenhuma)", "nenhuma", "-"}


def section(text: str, title: str) -> str:
    """Conteúdo de uma seção '## título' até a próxima seção '## '."""
    match = re.search(
        r"^##\s+" + re.escape(title) + r"\s*$(.*?)(?=^##\s|\Z)",
        text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    return match.group(1) if match else ""


def open_questions(spec: str) -> List[str]:
    items = []
    for line in section(spec, "Perguntas abertas").splitlines():
        line = line.strip()
        if not line.startswith("-"):
            continue
        content = line.lstrip("-").strip()
        if content.lower() not in EMPTY_QUESTION:
            items.append(content)
    return items


def evidenced_criteria(tasks: str) -> Set[str]:
    """CA-n com a segunda coluna preenchida na tabela de evidências."""
    found = set()
    for line in section(tasks, "Evidências").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and CA_RE.fullmatch(cells[0]) and cells[1]:
            found.add(cells[0])
    return found


def done_lot_criteria(migration: str) -> Set[str]:
    """CA-n citados em lotes concluídos ('- [x] ...') da seção Lotes."""
    found: Set[str] = set()
    for line in section(migration, "Lotes").splitlines():
        if re.match(r"^\s*-\s*\[[xX]\]", line):
            found.update(CA_RE.findall(line))
    return found


def check(spec_dir: Path) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    files = {n: spec_dir / n for n in ("spec.md", "plan.md", "tasks.md", "migration.md")}

    if not spec_dir.is_dir():
        return [f"pasta não encontrada: {spec_dir}"], []

    def read(name: str) -> str:
        return files[name].read_text(encoding="utf-8") if files[name].exists() else ""

    if not files["spec.md"].exists():
        if files["tasks.md"].exists() and not files["plan.md"].exists():
            warnings.append("modo rápido: só tasks.md (confirme que a mudança é trivial)")
        else:
            errors.append("spec.md ausente")
        return errors, warnings

    spec = read("spec.md")
    migration = read("migration.md")
    embedded_tasks = section(spec, "Tarefas")
    if files["tasks.md"].exists():
        mode, tasks = "completo", read("tasks.md")
    elif migration:
        mode, tasks = "migração", section(migration, "Lotes")
    elif embedded_tasks:
        mode, tasks = "enxuto", embedded_tasks
    else:
        mode, tasks = "completo", ""

    marks = TASK_RE.findall(tasks)
    done = sum(1 for m in marks if m.lower() == "x")

    status_match = STATUS_RE.search(spec)
    status = status_match.group(1).upper() if status_match else ""
    criteria = sorted(set(CA_RE.findall(section(spec, "Critérios de aceite"))))

    if not status:
        errors.append("spec.md sem linha 'Status:'")
    if not criteria:
        errors.append("spec.md sem critérios de aceite CA-n")

    questions = open_questions(spec)
    if status == "APROVADA" and questions:
        errors.append(f"spec APROVADA com perguntas abertas: {questions}")
    if done and status != "APROVADA":
        errors.append(f"{done} tarefa(s) concluída(s) com spec em status '{status or '?'}'")

    plan_text = read("plan.md") if files["plan.md"].exists() else section(spec, "Plano")
    if files["plan.md"].exists() or (mode == "enxuto" and plan_text.strip()):
        where = "plan.md" if files["plan.md"].exists() else "seção Plano do spec.md"
        missing = [c for c in criteria if c not in plan_text]
        if missing:
            errors.append(f"critérios sem estratégia de teste em {where}: {missing}")
    elif status == "APROVADA" and mode != "migração":
        warnings.append("spec aprovada sem plano (plan.md ou seção Plano)")

    if not tasks:
        if status == "APROVADA":
            warnings.append("tarefas ainda não criadas (tasks.md, seção Tarefas ou migration.md)")
    elif marks and done == len(marks):
        if mode == "migração":
            evidenced = done_lot_criteria(migration)
        else:
            evidenced = evidenced_criteria(read("tasks.md") if mode == "completo" else spec)
        missing = [c for c in criteria if c not in evidenced]
        if missing:
            errors.append(f"todas as tarefas concluídas, mas sem evidência para: {missing}")
    elif marks:
        label = "lote(s)" if mode == "migração" else "tarefa(s)"
        warnings.append(f"{len(marks) - done} de {len(marks)} {label} pendente(s)")

    return errors, warnings


def main(argv: List[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--all", action="store_true", help="trata cada caminho como pasta specs/")
    args = parser.parse_args(argv)

    dirs: List[Path] = []
    for path in args.paths:
        dirs.extend(sorted(p for p in path.iterdir() if p.is_dir()) if args.all else [path])

    failed = False
    for spec_dir in dirs:
        errors, warnings = check(spec_dir)
        label = "ERRO" if errors else "OK"
        print(f"[{label}] {spec_dir}")
        for msg in errors:
            print(f"  erro: {msg}")
        for msg in warnings:
            print(f"  aviso: {msg}")
        failed = failed or bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
