# Pack: React Native / Expo

Use quando `package.json` tiver `react-native` ou `expo`. Gerenciador pelo lockfile (veja o pack
Node.js/TypeScript). Confirme cada item no projeto.

## Comandos
| Ação | Comando |
|---|---|
| Dependências | `npm ci` / `pnpm install --frozen-lockfile` / `yarn install --frozen-lockfile` |
| Tipos | `npx tsc --noEmit` |
| Lint | `npm run lint` |
| **Testes afetados** (iteração) | `npx jest --findRelatedTests <arquivos alterados>` |
| Suíte + cobertura (final) | `npx jest --coverage` |
| Saúde do projeto Expo | `npx expo-doctor` |
| E2E (se o projeto usa) | Maestro (`maestro test .maestro/`) ou Detox |

`quality.json`: `coverage_regex` = `"All files\\s*\\|\\s*([\\d.]+)"`.

## Critérios de aceite de tela
Estados carregando · vazio · erro · sucesso · offline; iOS e Android quando diferem; texto grande.
Evidência: React Native Testing Library (`render`, `screen.getByRole`) para estados; E2E para
fluxos com módulos nativos.

## Pontos para a constituição
- Acessibilidade: `accessibilityLabel`/`accessibilityRole` em elementos tocáveis; buscar por
  `getByRole`/`getByLabelText` nos testes, não por `testID`, quando possível.
- Segredos nunca em `EXPO_PUBLIC_*` nem no bundle; config por `app.config.ts`/EAS.
- Módulos nativos: preferir os do SDK Expo; atualização de SDK segue a trilha de migração.
- Tokens de design centralizados (tema), nada de cores soltas.
