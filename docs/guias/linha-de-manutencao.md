# Corrigir só a versão em produção

A **linha de manutenção** é uma branch `release/<alvo>/X.Y` que recebe **só correções** da versão
que está em produção, sem levar junto o que já entrou na `main`. Desde a `hermes/v0.31.0`.

!!! warning "Desligada por padrão e ainda sem ensaio ao vivo"
    A função tem testes automáticos no engine, mas ainda não foi ensaiada de ponta a ponta num
    repositório real. Antes de depender dela num incidente, faça um ensaio num repositório de teste.

## Quando usar este guia

- A `main` já tem mudanças do **mesmo target** que não podem ir para produção agora.
- A correção é pequena, é um `fix`, e já está (ou vai entrar primeiro) na `main`.

| Situação | Use |
|---|---|
| A versão anterior funcionava | [Rollback](rollback.md): é o mais rápido |
| O que está na `main` pode ir junto | [Hotfix](hotfix.md) |
| Só a correção pode ir | Este guia |

## O que você precisa antes

- [ ] O [hotfix](hotfix.md) ligado no `hermes.yml` da `main`. Quem abre o PR para a linha é um
      **declarante**; quem aprova o PR urgente é um **aprovador de hotfix**.
- [ ] Linhas ligadas: `ciclo.linhas_de_manutencao: true` no `hermes.yml` da `main` (ou o padrão da
      org, `governanca.linhas_de_manutencao`).
- [ ] `'release/**'` no caller: `push: branches: [main, 'release/**']`.
- [ ] Depois disso, a plataforma rodou `hermes setup org --apply`. Ele cria o ruleset
      `hermes-linhas`.
- [ ] O repositório não usa `release/...` para outra coisa.

```yaml title="hermes.yml"
ciclo:
  canais: [pull_request, merge_main, hotfix_pr]
  hotfix: {declarantes: [acme*plantao], aprovadores: [acme*lideres]}
  linhas_de_manutencao: true
```

## Visão geral

São **três PRs**. A correção entra primeiro na `main` (isso se chama *upstream first*): assim a
próxima versão não traz o problema de volta.

```mermaid
flowchart LR
    M["1. PR na main<br/>fix/login"] --> C["2. PR na linha<br/>cherry-pick"]
    T["tag api/v1.2.3"] --> L["release/api/1.2"]
    L --> C
    C --> I["imagem nova<br/>(digest, versão 1.2.4)"]
    I --> U["3. PR urgente na main<br/>hermes: hotfix N para prod"]
    U --> P["prod e tag api/v1.2.4"]
```

## Passo a passo

1. **Corrija na `main`.** Use uma branch `fix/...` (uma `hotfix/` abriria também o PR urgente da
   `main`). Depois do merge, anote o SHA do commit.

2. **Crie a linha a partir da tag** que está em produção, se ela ainda não existe:

    ```bash
    git fetch --tags
    git push origin 'api/v1.2.3^{commit}:refs/heads/release/api/1.2'
    ```

    Num repositório com um target só, na raiz: `release/1.2` e a tag `v1.2.3`.

3. **Traga a correção** com `cherry-pick -x`, e iguale a governança à da `main`:

    ```bash
    git switch -c fix/login-1.2 origin/release/api/1.2
    git cherry-pick -x <sha-da-main>
    git checkout origin/main -- hermes.yml .github .hermes/waivers.yml
    git commit -m "chore: governança da main"     # só se algo mudou
    git push -u origin fix/login-1.2
    ```

4. **Abra o PR para a linha.** A linha `(cherry picked from commit ...)` precisa estar no **corpo**:

    ```bash
    gh pr create --base release/api/1.2 --title "fix(api): corrige login [INC-123]" \
      --body "(cherry picked from commit <sha-da-main>)"
    ```

    O PR precisa de dois checks verdes: `Hermes CI` e `Hermes Linha`.

5. **Faça o merge.** O Hermes publica a imagem (pelo digest, com a etiqueta `sha-<12>`; a versão
   `1.2.4` vai no registro) e abre, **para a `main`**, o PR
   `hermes: hotfix <N> para prod`.

6. **Aprove e faça o merge do PR urgente**, igual a um [hotfix](hotfix.md#5-peca-a-aprovacao). O
   pós-mortem também é cobrado igual.

## Como saber que deu certo

- A produção roda a `1.2.4` e existe a tag `api/v1.2.4` com o Release.
- O diff do PR urgente só tem o overlay de produção, a origem e o registro em `.hermes/hotfix/`.

## Problemas comuns

| Regra | O que fazer |
|---|---|
| `LIN001` | Use `release/<alvo>/X.Y` com um target que existe, e confira se o hotfix está ligado na `main` |
| `LIN002` | A linha precisa nascer da tag e só receber commits por PR. Nasceu errada? O ruleset impede apagar: peça à plataforma |
| `LIN003` | Só `fix`, sem `!`. O resto vai pela `main` |
| `LIN004` | Ponha a correção na `main` antes e a linha `(cherry picked from commit <sha>)` no corpo do PR |
| `LIN005` | Deixe só os arquivos do target que a correção mudou na `main` |
| `LIN006` | Rode o `git checkout origin/main -- ...` do passo 3. Arquivo que não existe mais na `main`: apague com `git rm` |
| `LIN007` | A plataforma roda `hermes setup org --apply` |
| `LIN008` | A produção não está na versão da linha (houve rollback ou outra entrega). Entregue pela `main` |
| `LIN009` | Falta o hotfix ou o `'release/**'` no caller |
| `LIN010` (aviso) | Você adaptou o cherry-pick. Revise o diff com cuidado |
| O check `Hermes Linha` não aparece | O engine do caller que veio com a tag é antigo (iguale à `main`, passo 3), ou as linhas estão desligadas |

## Limitações

- A linha não retoma targets de outros pushes, e digest em quarentena na produção é barrado no PR
  urgente dela (`QUA001`, desde a v0.33.0).
- Versão **fora de produção**: a linha publica a imagem, mas não há PR, tag nem Release.
- Correção que depende de um arquivo fora do target (por exemplo `Directory.Build.props`): recusada.
- Só o **primeiro** ambiente de produção recebe a linha.
- Com as linhas ligadas, a chave do App Entrega também vale em `release/*`: criar essas branches
  passa a exigir a mesma confiança que a `main`.

Detalhes e o porquê de cada regra:
[ADR 0026](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0026-linha-de-manutencao.md).
