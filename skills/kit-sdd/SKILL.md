---
name: kit-sdd
description: Fluxo padrão para qualquer pedido que crie ou altere código, testes, configuração ou comportamento em um repositório que usa o ai-delivery-kit (AGENTS.md cita o kit ou existe .kit/constitution.md). Acione automaticamente, mesmo sem o usuário citar a skill. Conduz spec, impacto, plano, implementação com testes e verificação, com modo enxuto para risco baixo/médio e trilha de migração para reescritas e trocas de stack. Não use para perguntas somente leitura.
---

# SDD — Spec-Driven Development

Nenhuma linha de código antes de existir uma spec que diga **o quê** e **por quê**, e um plano que
diga **como** e **como verificar**. Caminhos `assets/`, `references/` e `scripts/` são relativos à
pasta desta skill.

## 0. Classificar o pedido

| Tipo | Caminho | Artefatos |
|---|---|---|
| Bug sem causa confirmada | `$kit-systematic-debugging` primeiro; volte com a causa | — |
| Trivial (typo, texto, renomear local) | **Modo rápido**: pergunte se pode; vá ao passo 5 | `tasks.md` |
| Feature/ajuste de risco BAIXO ou MÉDIO | **Modo enxuto** | 1 arquivo: `spec.md` de `assets/spec-lite.md` |
| Risco ALTO (auth, pagamento, dados, contrato público, muitos módulos) | Fluxo completo | `spec.md`, `impact.md`, `plan.md`, `tasks.md` |
| Migração, reescrita, troca de stack/SDK | **Trilha de migração**: leia `references/migration.md` | `spec.md` + `migration.md` |

Na dúvida entre enxuto e completo, comece enxuto e promova se o impacto mostrar risco ALTO.
Sistema sem `docs/`? Sugira `$kit-system-mapping` só do recorte afetado.

## 1. Identificar a mudança

ID = issue/card (`123`, `ABC-123`) ou `LOCAL-<slug>`; com issue citado use `$kit-issue-intake`.
Artefatos em `specs/<ID>/`. Branch `<tipo>/<ID>-<slug>` se o projeto usar branches.

## 2. Ler contexto — somente o necessário

`AGENTS.md` e `.kit/constitution.md` sempre; `docs/` e `docs/adr/` só dos módulos tocados.
Não carregue o repositório inteiro. Se o cliente suportar subagentes, delegue a investigação a um
subagente de leitura e traga **só o resumo** (áreas, riscos, testes existentes) — o código lido não
precisa entrar na conversa principal.

## 3. Spec

Modo enxuto: `assets/spec-lite.md`. Fluxo completo: `assets/spec.md`. Preencha problema, escopo,
fora de escopo, critérios de aceite numerados (`CA-1`…) e perguntas abertas. Front-end/app: inclua
nos critérios os estados de tela que importam (carregando, vazio, erro, sucesso) e acessibilidade.

**Gate humano:** mostre a spec e peça aprovação. Pergunta aberta que afeta comportamento → pare e
pergunte; não invente regra de negócio. Só marque `Status: APROVADA` após o "sim".

## 4. Impacto e plano

- **Enxuto:** investigue o impacto sem gerar arquivo; preencha as seções `Plano` e `Tarefas` do
  próprio `spec.md`. Se aparecer risco ALTO, promova para o fluxo completo.
- **Completo:** `$kit-change-impact` → `impact.md`; `plan.md` de `assets/plan.md` (cada `CA-n`
  ligado a um teste) e `tasks.md` de `assets/tasks.md`. **Gate humano** no plano se risco MÉDIO/ALTO.
- Em ambos, acione **somente** o que se aplica: contrato público → `$kit-contract-first`; decisão
  estrutural → `$kit-architecture-review`; auth, dados pessoais, entrada externa, segredos →
  planeje `$kit-security-review`.

## 5. Implementar

- `$kit-test-guard baseline` antes de tocar no código (modo enxuto e migração: pode bastar rodar os
  testes da área afetada; a suíte completa fica para o final).
- Siga as tarefas na ordem e marque `[x]`. Teste do critério antes ou junto do código; ele precisa
  falhar sem a mudança.
- Durante a iteração rode **só os testes afetados** (comandos no `AGENTS.md`); suíte completa uma vez
  no fim. Algo fora do escopo apareceu? Pare e pergunte.

## 6. Verificar antes de declarar pronto

1. `$kit-test-guard final` — testes passando, cobertura sem queda. Mostre o resumo real.
2. Preencha `Evidências` para cada `CA-n` (no `spec.md` enxuto ou no `tasks.md`).
3. Atualize `docs/` se o comportamento documentado mudou.
4. `python3 scripts/check_specs.py specs/<ID>` — corrija tudo que for `erro`.
5. `$kit-code-review` no diff; `$kit-security-review` se planejado.

Termine com: o que mudou, como foi verificado, o que ficou pendente — em poucas linhas. Não faça
commit, push ou deploy sem pedido explícito.
