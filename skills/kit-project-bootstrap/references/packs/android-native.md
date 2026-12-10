# Pack: Android nativo (Kotlin / Jetpack Compose)

Use quando houver `build.gradle(.kts)` com plugin Android. Confirme cada item no projeto.

## Comandos
| Ação | Comando |
|---|---|
| Build | `./gradlew assembleDebug` |
| Lint | `./gradlew lint` (+ `ktlintCheck`/`detekt` se configurados) |
| **Testes afetados** (iteração) | `./gradlew :<modulo>:testDebugUnitTest --tests '<pacote.Classe>'` |
| Suíte (final) | `./gradlew testDebugUnitTest` |
| Instrumentados (device/emulador) | `./gradlew connectedDebugAndroidTest` |
| Cobertura | Kover (`./gradlew koverXmlReport`) ou JaCoCo, conforme o projeto |

## Critérios de aceite de tela
Estados carregando · vazio · erro · sucesso; rotação; fonte grande; tema escuro; tablets quando difere.
Evidência: testes de unidade para ViewModel/domínio; Compose UI test (`createComposeRule`,
`onNodeWithText`) para estados; screenshot test só se o projeto já usa.

## Pontos para a constituição
- Arquitetura adotada (MVVM/MVI, módulos) — uma por feature.
- Acessibilidade: `contentDescription`, alvos de toque ≥ 48dp, contraste.
- Segredos fora do APK; config por `buildConfigField`/flavors.
- Mudança de API com versões antigas do app em uso → `$kit-contract-first`.
