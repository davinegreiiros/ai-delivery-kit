# Pack: iOS nativo (Swift / SwiftUI / UIKit)

Use quando houver `*.xcodeproj`, `*.xcworkspace` ou `Package.swift`. Builds e testes exigem macOS
com Xcode. Confirme cada item no projeto.

## Comandos
| Ação | Comando |
|---|---|
| Dependências | SwiftPM resolve no build; CocoaPods: `pod install` |
| Lint/format | `swiftlint`, `swift-format lint -r .` (se o projeto usa) |
| **Testes afetados** (iteração) | `xcodebuild test -scheme <S> -destination '<dest>' -only-testing:<Alvo>/<Classe>` |
| Suíte + cobertura (final) | `xcodebuild test -scheme <S> -destination '<dest>' -enableCodeCoverage YES` |
| Pacote Swift | `swift test` (`--filter <Classe>` para afetados) |

Cobertura: `xcrun xccov view --report <.xcresult>`; extraia o total para `coverage_regex`.

## Critérios de aceite de tela
Estados carregando · vazio · erro · sucesso; Dynamic Type; modo escuro; iPhone/iPad quando difere.
Evidência: XCTest/Swift Testing para lógica e view models; XCUITest para fluxos; snapshot test só
se o projeto já usa.

## Pontos para a constituição
- Arquitetura adotada (MVVM, TCA…) — uma por módulo.
- Acessibilidade: `accessibilityLabel`, Dynamic Type e contraste em todo componente novo.
- Segredos fora do binário; configuração por `.xcconfig`/esquemas.
- Mudança de API com versões antigas do app em uso → `$kit-contract-first`.
