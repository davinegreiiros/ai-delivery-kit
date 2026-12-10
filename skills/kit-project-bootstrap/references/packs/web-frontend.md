# Pack: Front-end web (React, Next.js, Vue, Angular, Svelte)

Use junto com o pack Node.js/TypeScript (gerenciador, tipos, lint). Este pack cobre o que é
específico de interface.

## Testes afetados durante a iteração
| Runner | Comando |
|---|---|
| Vitest | `npx vitest related <arquivos alterados> --run` |
| Jest | `npx jest --findRelatedTests <arquivos alterados>` |
| Angular (Karma/Jest) | `npx ng test --include <caminho>` |
| E2E Playwright | `npx playwright test <arquivo.spec.ts>` |

Suíte completa com cobertura uma vez no fim (`$kit-test-guard`).

## Critérios de aceite de tela
Estados carregando · vazio · erro · sucesso; breakpoints (celular/desktop); teclado e foco;
tema escuro se existir. Evidência: Testing Library (`getByRole`) para estados; Playwright para
fluxos e screenshot (`toHaveScreenshot`) só se o projeto já usa regressão visual.

## Acessibilidade
- Elementos interativos acessíveis por papel e nome (`getByRole('button', { name })`).
- Verificação automática quando houver: `@axe-core/playwright` ou `jest-axe`.

## Pontos para a constituição
- Separar código de servidor e cliente (Next.js/Nuxt); segredos nunca em variáveis públicas
  (`NEXT_PUBLIC_*`, `VITE_*`).
- Design tokens centralizados (CSS variables/tema); nada de valores soltos.
- Orçamento de bundle/performance se o projeto mede (Lighthouse, Web Vitals).
