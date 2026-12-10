## Harness de agentes

Objetivo: entregar mudanças no app com spec aprovada, testes da área afetada e verificação
independente, gastando o mínimo de contexto.

**Porta de entrada (obrigatória):** antes de responder a qualquer pedido que envolva o código do
app, invoque a skill `app-orchestrator`. Ela faz a triagem — perguntas e mudanças triviais são
resolvidas direto, sem acionar a equipe.

Agentes em `.claude/agents/app-*.md`; orquestrador em `.claude/skills/app-orchestrator/`.

### Histórico de mudanças do harness
| Data | Mudança | Alvo | Motivo |
|---|---|---|---|
| {{DATE}} | Criação | app-orchestrator, app-scout, app-builder, app-verifier | Bootstrap pelo ai-delivery-kit |
