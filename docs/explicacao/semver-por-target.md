# SemVer por target

## O problema

Só o digest identificava o que estava em cada ambiente. Times e auditoria precisam de uma versão
legível por target, sem escrevê-la à mão.

## A decisão: a versão vem dos commits

**Base.** A versão parte da última tag estável do target: `<alvo>/vX.Y.Z` no monorepo, ou `vX.Y.Z`
para o target na raiz. Pré-releases não contam.

**Nível.** Entre os commits desde a base que tocam o caminho do target
([Conventional Commits](https://www.conventionalcommits.org/pt-br/)):

| Commit | Efeito |
|---|---|
| `feat` | MINOR |
| `fix` | PATCH |
| `!` no tipo ou `BREAKING CHANGE` | MAJOR |
| outros tipos (`docs`, `chore`, `ci`, ...) | nenhum |

Sem tag anterior, parte de `0.0.0` e nunca fica abaixo de `0.1.0`.

**Commit que toca vários targets.** Cada target decide, nesta ordem:

1. o rodapé `Versao: <alvo>=<major|minor|patch|nenhuma>`;
2. o escopo que nomeia o target, como `feat(loja-api,catalogo-kit): ...`;
3. sem escopo, ou com escopo que não é target, o tipo vale para todos;
4. um target tocado mas fora dos escopos recebe `patch` quando o commit é versionável.

Num squash com a lista de mensagens no corpo, cada linha `* tipo(escopo): ...` conta como um
commit.

```text title="Exemplo de commit em monorepo"
feat(loja-api): desconto por cupom

Versao: catalogo-kit=nenhuma
```

## Onde a versão aparece

| Momento | Onde |
|---|---|
| PR | `versions` no relatório e "Versões" no resumo: a versão **prevista**, que nunca reprova |
| Build na `main` | Tag `X.Y.Z-build.<execução>.<sha7>` na imagem e `version` no artefato |
| Promoção | `versao` no `hermes-origem.yaml` |
| Candidata | `alvos.<alvo>.versao` no manifesto e a tag `vX.Y.Z-rc.N` |
| Merge do PR de produção | Tag Git `<alvo>/vX.Y.Z`, tag `vX.Y.Z` na imagem e GitHub Release `<alvo> vX.Y.Z` |

As notas do Release são agrupadas em quebras, novidades e correções desde a versão anterior. O
CHANGELOG são essas notas, não um arquivo no target: commitar um arquivo mudaria o hash de conteúdo
e reconstruiria a imagem.

Se a tag já existe em outro commit, o target é pulado sem gravar nada. Reexecutar é seguro.

## Consequências

- O checkout precisa de histórico completo (`fetch-depth: 0`), o que o workflow do engine já faz.
- Sem tags no repositório, todo target começa em `0.1.0`.
- Ainda não tratado: a linha de manutenção `release/X.Y` (só patch).

ADR: [0013](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0013-semver-por-target.md).
