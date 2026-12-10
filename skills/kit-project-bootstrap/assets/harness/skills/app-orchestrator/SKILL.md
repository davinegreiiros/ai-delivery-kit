---
name: app-orchestrator
description: Porta de entrada deste repositório — invoque ANTES de responder a qualquer pedido sobre o app (feature, tela, ajuste, bug, refatoração, migração, upgrade de SDK). Faz a triagem, aciona o kit-sdd para a spec e coordena app-scout, app-builder e app-verifier. Use também em continuações - "continue", "próximo lote", "refaça", "ajuste o resultado anterior", "atualize a tela", "corrija o que o verifier apontou". Não use para perguntas que não envolvem o código.
---

# Orquestrador do app

Coordena **quem** faz cada parte. O **como** está nas skills `kit-*` e no pack da stack; o
**quê** está em `specs/<ID>/`. Modo de execução: **subagentes** (as etapas são sequenciais e
trocam dados por arquivo — não precisam conversar entre si). Chame cada agente pelo nome
(`app-scout`, `app-builder`, `app-verifier`), definidos em `.claude/agents/`. Cliente sem
subagentes: execute o papel na própria conversa seguindo o arquivo do agente, mantendo os mesmos
limites de saída.

| Papel | Agente | Dono de |
|---|---|---|
| Spec e gates humanos | conversa principal + `kit-sdd` | `specs/<ID>/spec.md` (e `migration.md`) |
| Investigação | `app-scout` | resumo de impacto / inventário |
| Implementação | `app-builder` | código + testes de uma tarefa ou lote |
| Verificação | `app-verifier` | veredito por tarefa ou lote |
| Fechamento | conversa principal | `kit-test-guard final`, `check_specs.py`, `kit-code-review` |

## Fase 0 — Triagem (sempre)

| Pedido | Ação |
|---|---|
| Pergunta sobre o código, explicação | Responda direto (use `app-scout` se exigir ler muitos arquivos). Pare. |
| Trivial (texto, cor já tokenizada, typo) | Modo rápido do `kit-sdd`: peça o ok, faça, rode `{{TEST_AFFECTED_CMD}}`. Pare. |
| Bug sem causa conhecida | `kit-systematic-debugging`; com a causa, volte à Fase 1 em modo enxuto. |
| Feature/ajuste | Fase 1 em **modo enxuto** (promova a completo se o scout disser ALTO). |
| Migração, upgrade de SDK, troca de lib | Fase 1 na **trilha de migração** do `kit-sdd`. |

Depois verifique o contexto: `specs/<ID>/` já existe? → é continuação: leia só o artefato da spec,
ache a primeira tarefa/lote sem `[x]` e retome da Fase 3. Pedido de refazer algo → reabra só a
tarefa afetada.

## Fase 1 — Spec (delegada ao `kit-sdd`)

1. Chame `app-scout` com o pedido e peça o resumo de impacto
   (ou o inventário, na migração). Só o resumo entra na conversa.
2. Escreva a spec pelo `kit-sdd` (modo enxuto: `spec.md` com Plano e Tarefas; migração:
   `spec.md` + `migration.md`).
3. **Gate humano:** aprovação da spec. Na migração, também do mapa de equivalências.

## Fase 2 — Plano

Modo enxuto: tarefas já estão no `spec.md`. Risco ALTO: plano completo com aprovação.
Tarefas grandes demais para um subagente (mais de ~5 arquivos) → divida antes de seguir.

## Fase 3 — Construir e verificar (loop por tarefa ou lote)

Para cada tarefa/lote sem `[x]`, em ordem:
1. Chame `app-builder` com: ID, texto da tarefa, CA-n, arquivos do scout.
2. Chame `app-verifier` com: ID, tarefa, arquivos alterados.
3. `REPROVADO` → devolva os problemas ao `app-builder` **uma vez**. Reprovou de novo → pare e
   mostre ao usuário o veredito (não tente indefinidamente).
4. `APROVADO` → marque `[x]` e registre a evidência de uma linha no artefato da spec; só então
   siga. Só o orquestrador marca `[x]`, e somente após `APROVADO` — tarefa reprovada fica `[ ]`.

Passe aos subagentes **caminhos e IDs**, não conteúdo: eles leem `specs/<ID>/` direto. Não copie
artefatos da spec para outro lugar.

## Fase 4 — Fechamento (conversa principal)

1. `kit-test-guard final` — suíte completa, uma vez.
2. `python3 <kit-sdd>/scripts/check_specs.py specs/<ID>`.
3. `kit-code-review` no diff; `kit-security-review` se a spec previu.
4. Resposta final em até 10 linhas: o que mudou, como foi verificado, pendências.
   Não faça commit, push ou deploy sem pedido explícito.

## Falhas

- Subagente falhou ou não respondeu → tente uma vez; depois siga sem o resultado e diga o que faltou.
- Scout e builder discordam sobre um arquivo → não apague nada; registre as duas versões com a
  origem e pergunte.
- Ambiente sem device/emulador → testes de integração ficam como pendência explícita, nunca "ok".

## Cenários de teste do harness

- "Mude o texto do botão Entrar" → modo rápido, sem subagentes.
- "Adicione filtro por data na lista de pedidos" → scout → spec enxuta → builder/verifier por tarefa.
- "Atualize o Flutter e o go_router" → trilha de migração com lotes.
- "Continue" com `specs/<ID>/` pela metade → retoma na primeira tarefa sem `[x]`.
