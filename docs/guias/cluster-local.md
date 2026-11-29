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

    Abra `http://localhost:3150`, entre no monorepo e vá na aba **Ambientes**. Depois do merge
    do PR que o portal pediu, o `./status.sh` mostra o digest novo.

6. Quando terminar: `./down.sh`.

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
