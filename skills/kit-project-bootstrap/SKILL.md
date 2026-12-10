---
name: kit-project-bootstrap
description: Prepara um repositório para usar o ai-delivery-kit com qualquer agente (Claude Code, Codex, Gemini, Copilot, Cursor) - cria AGENTS.md, arquivos-ponte por cliente, constituição, config de testes, docs/ e specs/. Use quando pedirem "prepare este repositório para o kit" ou "configure SDD neste projeto". Não implementa features.
---

# Bootstrap de projeto

Prepara a estrutura **sem alterar código da aplicação** e **sem sobrescrever** o que já existe.
Caminhos `assets/` e `references/` são relativos à pasta desta skill.

## 1. Verificar o estado

- `git status --short`: com mudanças não commitadas, avise e pergunte se continua.
- Já existe `.kit/constitution.md`? Então é **atualização**: compare com os assets e proponha só o
  que falta.

## 2. Inspecionar o projeto

Descubra pela evidência (manifests, CI, README, scripts), nunca por suposição:
linguagem, framework, gerenciador de pacotes, comandos de instalar/testar/lint/rodar, branch base,
convenção de commits (veja `git log --oneline -20`) e o comando para rodar **só os testes
afetados**. Se houver um pack em `references/packs/` para a stack, leia **só esse** e use-o para
preencher lacunas: `flutter.md`, `react-native.md`, `ios-native.md`, `android-native.md`,
`web-frontend.md` (com `node-typescript.md`), `node-typescript.md`, `python.md`.

Classifique a documentação: **EXISTENTE** (preserve, só acrescente), **PARCIAL** (mantenha o útil,
preencha lacunas) ou **AUSENTE/NOVO** (crie o mínimo, sem inventar arquitetura).

## 3. Criar os arquivos (somente os que não existem)

| Arquivo | Origem | Para quem |
|---|---|---|
| `AGENTS.md` | `assets/AGENTS.md` com stack e comandos reais | Codex, Copilot, Cursor, Gemini (via ponte) e humanos |
| `CLAUDE.md` | `assets/CLAUDE.md` (importa `@AGENTS.md`) | Claude Code |
| `GEMINI.md` | `assets/GEMINI.md` (importa `@AGENTS.md`) | Gemini CLI / Antigravity |
| `.kit/constitution.md` | `assets/constitution.md`, com a seção "Perfil do projeto" preenchida | todos |
| `.kit/quality.json` | `assets/quality.json` com o comando real de testes | `kit-test-guard` |
| `docs/README.md` | visão mínima; para mapeamento completo use `$kit-system-mapping` | todos |
| `docs/adr/`, `specs/` | pastas com `.gitkeep` | todos |

`AGENTS.md`, `CLAUDE.md` ou `GEMINI.md` já existe? **Acrescente** a seção do kit ao final, sem
remover conteúdo. Adicione `.kit/quality/` ao `.gitignore` (resultados locais do test guard).

## 4. Harness de agentes para Claude Code (opcional, pergunte)

Para apps e front-end (ou qualquer projeto com mudanças frequentes), ofereça instalar o harness:
um orquestrador que faz triagem e três subagentes que leem, implementam e verificam fora da
conversa principal — é o que mais reduz tokens em trabalho contínuo e em migrações.

| Arquivo no projeto | Origem |
|---|---|
| `.claude/skills/app-orchestrator/SKILL.md` | `assets/harness/skills/app-orchestrator/SKILL.md` |
| `.claude/agents/app-scout.md` | `assets/harness/agents/app-scout.md` |
| `.claude/agents/app-builder.md` | `assets/harness/agents/app-builder.md` |
| `.claude/agents/app-verifier.md` | `assets/harness/agents/app-verifier.md` |
| seção ao final do `CLAUDE.md` | `assets/harness/CLAUDE-harness.md` |

- Substitua `{{TEST_AFFECTED_CMD}}`, `{{ANALYZE_AFFECTED_CMD}}` e `{{DATE}}` pelos valores reais
  do projeto (do pack da stack). Depois rode `grep -rn "{{" .claude CLAUDE.md`: nenhum resultado.
- Já existe `.claude/agents/` ou `.claude/skills/` com nomes iguais? Não sobrescreva; mostre a
  diferença e pergunte.
- Mudanças futuras no harness ganham uma linha no histórico da seção do `CLAUDE.md`.

**Hooks (opcional, pergunte):** código que roda sempre, sem gastar tokens — bloqueia edição de
arquivos gerados e de segredos, e formata cada arquivo editado com o formatador da stack
(`dart format`, prettier do projeto, ktlint, swift-format, ruff) quando instalado.

| Arquivo no projeto | Origem |
|---|---|
| `.claude/hooks/guard.py` | `assets/harness/hooks/guard.py` |
| `.claude/settings.json` | `assets/harness/settings.json` |

Já existe `.claude/settings.json`? **Mescle** as entradas de `hooks`, sem apagar as existentes.
Requer `python3` no PATH (no Windows, troque por `python` ou `py` no comando). Não coloque testes
em hooks: são lentos e a saída gasta contexto.

## 5. CI (opcional, pergunte)

Projeto no GitHub? Ofereça copiar `assets/github-workflow.yml` para
`.github/workflows/kit-specs.yml`. Ele valida `specs/` em cada PR, começa **informativo**
(`continue-on-error: true`) e pode virar bloqueante depois que o time confiar no gate.

## 6. Encerrar

Mostre a lista de arquivos criados/alterados e o diff. Sugira `$kit-system-mapping` se a
documentação ficou AUSENTE/PARCIAL. **Não faça commit.**
