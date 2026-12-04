# Saída de uma pessoa

## Quando usar

Alguém saiu da empresa, do time, ou perdeu o acesso.

## O que você precisa

- Ser owner da org.
- O login da pessoa no GitHub (nos exemplos, `ana`).

## Passo a passo

1. **Remova da org** (ou do time). Isso corta o acesso aos repositórios.

2. **Ela é a dona do `HERMES_PAT`?** Com a saída, o token para de alcançar a org e **a entrega para**
   onde não há App. Troque antes, se puder: veja [Segredo vazado › PAT](segredo-vazado.md#pat-hermes_pat).
   Com os [GitHub Apps](../guias/configurar-apps.md), nada para.

3. **Ela tinha chaves de App na máquina** (`~/.hermes-apps/`), ou rodou `hermes apps criar`? Troque as
   chaves: veja [Segredo vazado › Chave de App](segredo-vazado.md#chave-de-github-app).

4. **Tire o login dos arquivos.** Cada um num PR:

    | Onde | Campo |
    |---|---|
    | `<org>/.github`: `hermes-org.yml` | `aprovadores_padrao`, `administradores` |
    | `hermes.yml` de cada repositório | `aprovadores` e `aceite` dos ambientes; `declarantes` e `aprovadores` do hotfix |
    | `CODEOWNERS` de cada repositório | linhas com o login |
    | `.hermes/waivers.yml` | `dono` (o waiver precisa de um dono que exista) |

    Para achar:

    ```bash
    gh search code "ana" --owner acme --filename hermes.yml
    gh search code "ana" --owner acme --filename CODEOWNERS
    ```

5. **Sobrou alguém?** Confira se cada ambiente de produção ainda tem pelo menos **duas** pessoas que
   podem aprovar: o autor do PR e quem participou da mudança não contam. E se a org ainda tem dois owners.

6. **PRs abertos por ela:** feche ou passe para outra pessoa.

7. **Portal:** quem saiu da org (ou do time permitido) perde o acesso em até 1 minuto, mesmo com a
   sessão aberta. Para derrubar todas as sessões, troque o `HERMES_PORTAL_SESSION_SECRET` **sem** pôr o
   antigo em `HERMES_PORTAL_SESSION_SECRET_PREVIOUS`.

!!! tip "Time em vez de login"
    Um time (`acme*lideres`) evita o passo 4, porque basta tirar a pessoa do time. Exige o
    [App Hermes Leitura](../guias/configurar-apps.md).

## Como saber que acabou

- A busca do passo 4 não acha mais o login.
- `hermes setup org acme --config hermes-org.yml` mostra só `ok`.
- Uma entrega de teste passou sem aviso `⚠` e com o autor esperado.

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| Entrega com `HERMES_TOKEN ausente` ou erro 401 | O PAT era dela. Configure o App ou troque o PAT |
| `PRD001` que ninguém resolve | Ela era a única aprovadora. Mude a lista num PR próprio: vale depois do merge |
| PR parado esperando revisão de *code owner* | O `CODEOWNERS` só tinha ela. Um owner ajusta |
