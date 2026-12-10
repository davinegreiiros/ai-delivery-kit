# Pack: Flutter / Dart

Use quando houver `pubspec.yaml`. Confirme cada item no projeto; o pack só sugere.

## Comandos
| Ação | Comando |
|---|---|
| Dependências | `flutter pub get` |
| Análise estática | `flutter analyze` (só a área: `flutter analyze lib/features/<x>`) |
| Formatação | `dart format --set-exit-if-changed .` |
| Correções automáticas | `dart fix --apply` (migrações de API/lints) |
| **Testes afetados** (iteração) | `flutter test test/features/<x>/` ou `flutter test --name "<trecho>"` |
| Suíte + cobertura (final) | `flutter test --coverage` |
| Golden (atualizar referência) | `flutter test --update-goldens test/features/<x>/` |
| Integração (device/emulador) | `flutter test integration_test/` |
| Código gerado | `dart run build_runner build --delete-conflicting-outputs` |
| Rodar | `flutter run --flavor <f> --dart-define-from-file=<env>.json` |

Testes espelham `lib/`: `lib/features/<x>/…` → `test/features/<x>/…`. É isso que permite rodar só
os testes afetados durante a iteração; a suíte completa roda uma vez no fim (`$kit-test-guard`).

`quality.json`: `test_command` = `flutter test --coverage && lcov --summary coverage/lcov.info`,
`coverage_regex` = `"lines\\.*:\\s*([\\d.]+)%"` (requer `lcov`).

## Critérios de aceite de tela
Para cada tela/componente com regra, os CA-n cobrem os estados que existem de fato:
carregando · vazio · erro (com ação de tentar de novo) · sucesso · sem conexão, se o app é
offline-first. Mais, quando aplicável: tamanhos (celular/tablet, orientação), tema claro/escuro,
texto grande (`textScaler`), plataforma (iOS/Android/web) quando o comportamento difere.

| Tipo de CA | Teste que é a evidência |
|---|---|
| Regra de negócio, estado, repositório | unitário (`test/`) |
| O que a tela mostra/faz em cada estado | widget test (`testWidgets`, `pumpWidget`, `find`) |
| Fidelidade visual ao design | golden test — **só se o projeto já usa** (fontes/plataforma afetam) |
| Fluxo ponta a ponta, plugins nativos | `integration_test/` |

## Acessibilidade (widget tests)
- Rótulos: `Semantics`/`semanticLabel` em ícones e imagens com significado.
- Guias prontas do `flutter_test`: `expect(tester, meetsGuideline(androidTapTargetGuideline))`,
  `iOSTapTargetGuideline`, `labeledTapTargetGuideline`, `textContrastGuideline`.
- Habilite com `final handle = tester.ensureSemantics();` e `handle.dispose()` no fim.

## Pontos para a constituição
- Gerência de estado adotada (Bloc, Riverpod, Provider…) — uma só por módulo; não misturar.
- Estrutura por feature (`lib/features/<x>/{data,domain,presentation}`) se o projeto já segue.
- Design system: cores, tipografia e espaçamentos vêm do `ThemeData`/`ThemeExtension`, nunca
  valores soltos nos widgets. Design aprovado (Figma, ferramenta de IA) é a fonte da verdade visual.
- Arquivos gerados (`*.g.dart`, `*.freezed.dart`) não são editados à mão.
- Segredos fora do app; ambiente por `--dart-define`/flavors.
- Versões antigas do app continuam em uso: mudança de API exige `$kit-contract-first`.
- Strings visíveis via i18n (`intl`/`l10n.yaml`) se o projeto já é localizado.

## Migrações comuns (use a trilha de migração do `kit-sdd`)
- **Upgrade de SDK Flutter/Dart:** `flutter upgrade` em branch própria → `dart fix --apply` →
  `flutter analyze` zerado → atualizar dependências com `flutter pub outdated`, uma por lote.
- **Material 2 → 3:** tokens em `ColorScheme.fromSeed`/tema; revisar componentes por tela, com golden.
- **Navegação → go_router:** rotas e deep links mapeados primeiro (inventário), depois por fluxo.
- **Troca de gerência de estado:** por feature, nunca duas abordagens na mesma feature.
- **Outra stack → Flutter (ex.: Expo/React Native):** L0 com tema, rotas, HTTP, auth e storage;
  equivalências de pacotes (`expo-secure-store` → `flutter_secure_storage`, etc.) decididas uma vez.
