# Ver o deploy de verdade num cluster local

O Hermes só muda arquivos no Git: o digest de cada ambiente fica no overlay
`infra/kubernetes/kustomize/<target>/overlays/<ambiente>/`. Quem coloca isso no cluster é uma
ferramenta de GitOps, como o **Argo CD**. Este guia sobe tudo na sua máquina com o
[kind](https://kind.sigs.k8s.io/) (Kubernetes dentro de contêineres), para você ver a promoção
virar pod.

## Quando usar este guia

- Você quer ver, na prática, o que acontece depois do merge de uma promoção.
- Você quer testar se o `deployment.yaml` do seu target sobe de verdade.

## O que você precisa antes

- [ ] Docker ou Podman.
- [ ] O repositório `hermes-engine` clonado. Os scripts ficam em `examples/cluster-local/`.
- [ ] Se as imagens do registry forem privadas: um token com leitura de pacotes em `GHCR_TOKEN`.

## Visão geral

```mermaid
flowchart LR
    M["Merge do PR de promoção"] --> O["overlay do ambiente na main<br/>(digest novo)"]
    O --> A["Argo CD lê a main<br/>(a cada ~60 s)"]
    A --> K["Deployment no namespace<br/>repo-ambiente"]
    K --> P["Pod com a imagem@digest"]
```

## Passo a passo

1. Suba o cluster e o Argo CD (pode rodar de novo quantas vezes quiser):

    ```bash
    cd hermes-engine/examples/cluster-local
    GHCR_TOKEN="$(gh auth token)" ./up.sh
    ```

2. Veja cada aplicação, se está sincronizada e saudável, e a imagem rodando:

    ```bash
    ./status.sh
    ```

3. Abra a tela do Argo CD seguindo o `README.md` da pasta (port-forward e senha inicial).
4. Faça o merge de uma promoção e rode `./status.sh` de novo depois de um minuto: o digest do
   ambiente muda.
5. Para pedir promoções com o portal rodando no seu computador, sem configurar o login com
   GitHub, use um token só, com a opção de desenvolvimento
   (veja [Em nome de quem o portal pede](promover-sob-demanda.md#em-nome-de-quem-o-portal-pede)):

    ```bash
    cd hermes-portal
    export HERMES_PORTAL_SOURCE=github
    export HERMES_PORTAL_REPOS=<org>/<repo>,<org>/<outro-repo>
    export HERMES_PORTAL_TOKEN="$(gh auth token)"
    export HERMES_PORTAL_DISPATCH_USES_READ_TOKEN=true
    npm run build && npx next start -p 3150
    ```

    Abra `http://localhost:3150`, entre no monorepo › **Ambientes**. Depois do merge
    do PR que o portal pediu, o `./status.sh` mostra o digest novo.

6. Quando terminar: `./down.sh`.

## Avisar o Hermes que a promoção foi implantada

Desde a v0.35.0. Opcional. Sem aviso, o Hermes não sabe quando o Argo CD aplicou a promoção (veja
[Como o Hermes sabe que o cluster aplicou](../explicacao/promocao-por-pr.md#como-o-hermes-sabe-que-o-cluster-aplicou)).
O **Argo CD Notifications**, que já vem com o Argo CD, posta um **GitHub Deployment** no repositório
para cada Application:

| Campo | Valor |
|---|---|
| `ref` | o commit da `main` que o Argo CD sincronizou |
| `environment` | `<ambiente>/<target>`, das etiquetas `hermes/env` e `hermes/target` da Application |
| estado | `success` quando sincronizou e ficou `Healthy`; `failure` quando a sincronização falhou ou a saúde ficou `Degraded` |

1. Crie uma **GitHub App do CD**, separada das Apps do Hermes, com a permissão de repositório
   **Deployments: Read and write**, e instale nos repositórios. Guarde o App ID, o Installation ID
   e a chave privada (`.pem`) **fora** do repositório.
2. Suba o cluster com as três variáveis. A chave só vai para um Secret dentro do cluster:

    ```bash
    cd hermes-engine/examples/cluster-local
    CD_APP_ID=<app-id> CD_APP_INSTALLATION_ID=<installation-id> CD_APP_KEY_FILE=~/cd-app.pem \
      GHCR_TOKEN="$(gh auth token)" ./up.sh
    ```

    O `up.sh` configura o serviço `github` do Argo CD Notifications, os modelos e gatilhos
    `hermes-implantado` e `hermes-falhou`, e assina cada Application.

    **Sem App** (só no cluster local e em demonstrações, desde a v0.46.3): troque as três
    variáveis `CD_APP_*` por um token com **Deployments: escrita** nos repositórios. O `up.sh`
    sobe um relay pequeno (`hermes-cd-relay`, no namespace `argocd`) que recebe o webhook do
    Notifications e posta o Deployment com o mesmo `ref` e `environment` da tabela acima. O token
    fica só num Secret do cluster:

    ```bash
    CD_GITHUB_TOKEN="$(gh auth token)" GHCR_TOKEN="$(gh auth token)" ./up.sh
    ```

    O Deployment fica no nome de quem é dono do token. Numa org, prefira a App do CD (ou, se
    precisar do relay, o token de uma conta de serviço).

3. Ligue a espera no `hermes.yml` do repositório, num PR (o padrão é desligado):

    ```yaml
    ciclo:
      implantacao: {confirmar: true, prazo_minutos: 15}
    ```

    !!! tip "Recomendado: ligue assim que o CD postar os Deployments"
        Sem a confirmação, o Hermes segue (smoke, próximo PR e, em produção, tag e Release)
        mesmo se o pod nunca subiu. Com ela, uma implantação que falhou para a cadeia com
        `DPL001`, e o comentário **Caminho até produção** do PR mostra o ambiente como `❌`
        (falhou) ou `⚠️` (sem confirmação) (desde a v0.46.3). Só não ligue **antes** de o CD
        postar os Deployments: aí toda promoção para com `DPL001`.

    !!! warning "Repositório com banco (Liquibase)"
        O rollout com o Liquibase demora mais. Ponha `progressDeadlineSeconds: 300` no
        `base/deployment.yaml` de cada target (o `hermes init` e o `hermes novo` já geram assim
        desde a v0.46.3) ou suba `prazo_minutos` para `20`. Sem isso, a falha do rollout pode
        chegar depois do prazo e o `DPL001` sai como "não confirmada no prazo" em vez de "falhou".

4. Faça o merge de uma promoção. Na aba **Deployments** do repositório aparece, por exemplo,
   `dev/loja-api` com o commit do merge. Pelo terminal:

    ```bash
    gh api repos/acme/loja/deployments --jq '.[] | [.environment, .sha[:7]] | @tsv'
    ```

    O log do job **entrega** mostra `implantação de a1b2c3d confirmada em dev (loja-api)`.

!!! warning "Dois detalhes no seu próprio Argo CD"
    Se você configurar o Notifications à mão (fora do `up.sh`), o modelo precisa de
    `requiredContexts: []`, senão o GitHub recusa o Deployment enquanto o `Hermes CI` do commit não
    termina, e de `autoMerge: false`, senão o GitHub tenta fazer merge da branch padrão no commit.
    Não use `hermes-entrega` como nome de ambiente: é o environment do job de entrega.

Flux e scripts também servem: o Hermes não conhece o CD, só lê o GitHub Deployment.

## Como saber que deu certo

- `./status.sh` mostra `Synced` e `Healthy`, e o digest do pod é igual ao do overlay na `main`.
- O `/health` do serviço responde `{"status":"ok"}`.

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| `container has runAsNonRoot and image has non-numeric user` | No Dockerfile, use um usuário numérico: `USER $APP_UID` (.NET) ou `USER 1000` |
| `inotify instances has been reached` ou `too many open files` | Aumente o limite da máquina: `sudo sysctl -w fs.inotify.max_user_instances=512` |
| `ImagePullBackOff` com `unauthorized` | As imagens são privadas: rode o `up.sh` com `GHCR_TOKEN` |
| Um ambiente segue `Degraded` depois de corrigir o Dockerfile | A correção só chega com a imagem nova. Promova até esse ambiente (o deploy antigo continua com a imagem velha) |
| App `Progressing` para sempre | O pod não fica pronto. Veja `kubectl describe pod` no namespace `<repo>-<ambiente>` |
| `DPL001` no Hermes: implantação não confirmada | O `up.sh` rodou sem as variáveis `CD_APP_*` (nem `CD_GITHUB_TOKEN`), a App do CD não tem Deployments: write ou não está instalada no repositório, ou a Application não sincronizou (veja `./status.sh`) |
