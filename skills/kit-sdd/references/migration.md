# Trilha de migração

Use quando a mudança é **trocar a base inteira ou grande parte dela**, em front-end ou backend:
reescrita entre stacks (Expo/React Native → Flutter, Ionic → nativo, monólito → serviços, Express →
NestJS), salto de versão de SDK/framework/linguagem, troca de ORM, banco, gerência de estado,
navegação ou biblioteca de UI. Migração é trabalho em lote e repetitivo: **uma spec para a
migração inteira**, não uma spec por tela ou endpoint.

## Artefatos — `specs/<ID>/`

| Arquivo | Conteúdo | Quando |
|---|---|---|
| `spec.md` | `assets/spec-lite.md`: objetivo, fora de escopo, critérios de paridade globais (CA-n) | uma vez, com gate humano |
| `migration.md` | inventário, mapa de equivalências e lotes (modelo abaixo) | uma vez; atualizado a cada lote |

Não crie `impact.md`/`plan.md`/`tasks.md` por lote: o inventário **é** o impacto e os lotes
**são** as tarefas. Isso é o que mantém o custo em tokens proporcional ao trabalho.

## 1. Inventário (uma vez, por subagente de leitura)

Liste o sistema de origem em uma tabela compacta — não copie código para a spec:

```markdown
## Inventário
| # | Tela/fluxo/endpoint | Origem (arquivo) | Dependências externas | Complexidade | Lote |
|---|---|---|---|---|---|
| 1 | Login | app/(auth)/login.tsx | expo-secure-store | M | L1 |
```

## 2. Mapa de equivalências (decidido uma vez, vira regra)

Uma linha por conceito; cada lote consulta o mapa em vez de redecidir.

```markdown
## Equivalências
| Conceito | Origem | Destino | Observação |
|---|---|---|---|
| Navegação | expo-router | go_router | deep links: mesmas rotas |
| Estado | zustand | Riverpod | um provider por feature |
| Armazenamento seguro | expo-secure-store | flutter_secure_storage | migrar chaves no 1º login |
| Design tokens | theme.ts | ThemeData + ThemeExtension | cores/tipografia do design aprovado |
```

Decisão estrutural relevante (estado, navegação, arquitetura de pastas) → `$kit-architecture-review`
**uma vez** e registre o ADR no mapa.

## 3. Lotes

Agrupe 1–5 itens por lote, da fundação para as folhas: **L0 fundação** (front: tema/tokens,
navegação, cliente HTTP, auth, i18n; backend: config, conexão, auth, observabilidade) → fluxos
críticos → demais itens → remoção do legado. Backend com consumidores ativos: mantenha o contrato
(`$kit-contract-first`) e migre por trás dele, com os dois lados rodando até o corte.

```markdown
## Lotes
- [ ] L0 Fundação — tema, rotas, cliente HTTP, auth
  - Verificação: analyze ✓ · testes afetados ✓ · golden/screenshot das telas ✓ · paridade ✓
- [ ] L1 Login, Cadastro (CA-1, CA-2)
```

Por lote, em ordem:
1. Implementar só o lote (consultar Inventário e Equivalências; nada fora do lote).
2. Análise estática e **testes só dos arquivos afetados** (comandos no pack da stack).
3. Paridade: front → golden test ou screenshot de cada estado (carregando, vazio, erro, sucesso)
   comparado com a origem ou o design aprovado; backend → mesmas respostas para as mesmas
   requisições (testes de contrato, comparação lado a lado ou tráfego espelhado).
4. Marcar `[x]` com uma linha de evidência. Divergência de paridade aceita → registre no lote.

**Gate humano:** só na spec, no mapa de equivalências e em lote de risco ALTO (pagamento, auth,
dados pessoais → `$kit-security-review`). Os demais lotes seguem sem pausa.

## 4. Encerramento

- Suíte completa uma vez (`$kit-test-guard final`), não a cada lote.
- Checklist de paridade: todas as telas do inventário com lote `[x]`; deep links, push,
  permissões, armazenamento e analytics equivalentes; dados do app antigo migrados.
- `docs/` atualizado com a nova arquitetura; legado removido em lote próprio.

## Design feito com IA ou em ferramenta de design

Trate o design aprovado como **fonte da verdade visual**: extraia tokens (cores, tipografia,
espaçamentos, raios) para o tema no L0 e referencie-os nos widgets; nunca valores soltos. Cada
lote compara o resultado com a tela de design correspondente.
