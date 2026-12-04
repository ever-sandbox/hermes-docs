# Segredo vazado

## Quando usar

Um token, uma chave ou um endereço apareceu onde não devia: log, chat, código, print.

## O que você precisa

- Ser owner da org ou dono da credencial.

!!! danger "Primeiro invalide, depois investigue"
    Apagar a mensagem ou o commit **não** resolve: alguém pode ter copiado. Só a troca resolve.

## Qual vazou?

| O que | Alcance | Vá para |
|---|---|---|
| `HERMES_PAT` | O que o token da pessoa pode fazer | [PAT](#pat-hermes_pat) |
| Chave de um GitHub App (`.pem`) | As permissões daquele App | [Chave de App](#chave-de-github-app) |
| `HERMES_TEAMS_WEBHOOK` ou `HERMES_TEAMS_CANAIS` | Postar mensagens falsas no canal | [Teams](#endereco-do-teams-webhook) |
| Segredo do portal | Sessões e leitura do portal | [Portal](#segredos-do-portal) |
| Senha do seu sistema, no código | Depende do sistema | [Segredo no código](#segredo-no-codigo-sec001) |

## PAT (`HERMES_PAT`)

1. **Revogue** o token. O dono: **Settings → Developer settings → Personal access tokens**. Se o dono
   não está, um owner revoga um token *fine-grained* em **Settings da org → Personal access tokens**.
2. **Veja o que ele fez:** PRs, branches, tags e Releases em nome do dono, desde a data do vazamento.
   No plano que tem, use também o *audit log* da org.
3. Tem os [GitHub Apps](../guias/configurar-apps.md)? **Apague o secret e não crie outro:**

    ```bash
    gh secret delete HERMES_PAT --org acme
    ```

4. Não tem? Crie um token novo, só com **Contents** e **Pull requests** nos repositórios governados, e
   troque o secret: `gh secret set HERMES_PAT --org acme --visibility all`.
5. Confira se algum repositório tem uma **cópia** do secret (`gh secret list --repo acme/loja`).

Enquanto não há token, o CI continua, mas a entrega para.

## Chave de GitHub App

1. Na página do App: **Private keys → Generate a private key**.
2. **Troque a chave** onde ela é usada:

    ```bash
    # Entrega: em cada repositório de produto
    gh secret set HERMES_ENTREGA_CHAVE --repo acme/loja --env hermes-entrega < nova.pem
    # Governança: só no .github
    gh secret set HERMES_GOVERNANCA_CHAVE --repo acme/.github --env hermes-governanca < nova.pem
    # Leitura: na org
    gh secret set HERMES_LEITURA_CHAVE --org acme --visibility all < nova.pem
    ```

3. **Apague a chave antiga** na página do App. Um token já emitido vale no máximo uma hora; se não dá
   para esperar, **suspenda a instalação** do App e reative depois.
4. Vazou a da **Governança**? É a mais grave. Veja o que mudou:

    ```bash
    hermes setup org acme --config hermes-org.yml          # o plano mostra o que está diferente
    hermes apps conferir acme --config hermes-org.yml
    ```

    Confira rulesets com *bypass*, environments e colaboradores novos. Use um `hermes-org.yml` que
    você sabe que está certo, e não o que pode ter sido alterado.

5. Apague os arquivos `.pem` da sua máquina. As chaves antigas guardadas em `~/.hermes-apps/<org>/`
   também.

## Endereço do Teams (webhook)

1. No Teams, **apague** o webhook antigo e crie outro no mesmo canal.
2. Troque o secret (`HERMES_TEAMS_WEBHOOK` ou o JSON inteiro de `HERMES_TEAMS_CANAIS`).
3. Teste com [`hermes notificar teste`](../guias/teams.md#5-teste).
4. Avise o canal que mensagens do período podem ser falsas.

## Segredos do portal

| Segredo | O que fazer |
|---|---|
| `HERMES_PORTAL_SESSION_SECRET` | Gere outro (32 caracteres ou mais) e reinicie, sem usar o `HERMES_PORTAL_SESSION_SECRET_PREVIOUS` (ele manteria o vazado valendo). Todos entram de novo. Se os cookies também podem ter vazado, as pessoas revogam o acesso do portal em **Settings → Applications** |
| `HERMES_PORTAL_OAUTH_CLIENT_SECRET` | Gere outro na página do App do login, troque, apague o antigo |
| `HERMES_PORTAL_TOKEN`, `HERMES_PORTAL_DISPATCH_TOKEN` | Revogue, gere outro com o mínimo de permissão, reinicie |

## Segredo no código (`SEC001`)

1. **Troque a senha no sistema** dono dela, antes de mexer no Git.
2. Remova do código e use secret. O `SEC001` não aceita waiver.
3. O histórico do Git continua com o valor antigo: por isso o passo 1 é o que importa.

## Como saber que acabou

- A credencial antiga não funciona mais.
- Uma entrega de teste passou, com o App como autor do PR (ou com o PAT novo).
- Ficou registrado o que foi exposto, por quanto tempo e o que foi conferido.

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| `⚠ usando o PAT de reserva: a emissão do token da App falhou` | A chave nova não chegou àquele repositório. Repita o passo 2 |
| `HERMES_TOKEN ausente` na entrega | Não há App nem PAT. Configure um e reexecute **todos** os jobs |
| `apague a cópia de ...: a chave só pode ficar no environment` no plano | Alguém guardou a chave na org ou no repositório. Apague aquela cópia |
