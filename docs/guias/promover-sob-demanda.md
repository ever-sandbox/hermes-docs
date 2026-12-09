# Promover pelo portal (ou pelo Actions)

Normalmente você não precisa pedir promoção: depois de cada merge, o Hermes abre sozinho o PR do
ambiente seguinte. Este guia é para quando a cadeia **parou** e você quer andar com ela de novo.
Desde a `hermes/v0.25.0`.

Pedir a promoção **só abre o PR**. Nada muda no ambiente até o PR passar no `Hermes CI`, ter as
aprovações que o ambiente exige e entrar (pela fila de merge, se a org usa).

## Quando usar este guia

- Alguém fechou o PR `hermes: promover <ambiente>` sem querer (ou de propósito, para esperar).
- Um ambiente estava congelado (`ciclo.entrega.pausar`) e foi descongelado. Tirar o ambiente
  da lista não reabre nada sozinho.
- Você quer levar para `homolog` só um target do monorepo, e não todos.

## O que você precisa antes

- [ ] Permissão de escrita no repositório (quem só lê recebe "sem permissão").
- [ ] O repositório na `hermes/v0.25.0` ou mais nova (atual: `hermes/v0.46.3`), com o arquivo
      `.github/workflows/hermes-promover.yml` (o `hermes init` cria; o portal avisa se faltar).
- [ ] Um motivo curto. Ele vai para o PR.
- [ ] Saber que **quem pede não aprova** a entrega (desde a v0.33.0). Vai aprovar a produção? Peça a
      outra pessoa para disparar.

## Visão geral

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Você
    participant P as Portal (ou Actions)
    participant H as Hermes
    participant GH as GitHub (PR)
    participant A as Argo CD

    Dev->>P: Promover homolog (motivo)
    P->>H: dispara hermes-promover.yml
    H->>H: confere: ambiente existe? está congelado? algo mudou?
    H->>GH: abre "hermes: promover homolog (sha7)"
    Note over GH: Hermes CI, aprovações e fila de merge, como sempre
    Dev->>GH: revisa e faz o merge
    GH-->>A: overlay de homolog mudou na main
    A->>A: aplica o digest novo no cluster
```

## Passo a passo pelo portal

1. Abra o portal. Na página inicial (`/monorepos`), clique no seu monorepo.
2. Entre no monorepo › **Ambientes** (na barra lateral ou nas abas do topo). O endereço é
   `/monorepos/<repo>/ambientes`.
3. Veja o quadro **Versões por ambiente**: cada linha é um target e cada coluna um ambiente,
   com a versão (`v1.4.0`, `v1.5.0-rc.3`...) e o digest.
4. Desça até **Pode receber**. Para cada ambiente, ele lista o que está na origem
   (`promove_de`) e ainda não chegou ali, com a versão de hoje e a que vai entrar.
5. Clique em **Promover todos** ou em **Só este**, ao lado de um target.
6. Confira o diálogo: destino, targets e versões de → para. Escreva o motivo e clique em
   **Pedir a promoção**.
7. O portal mostra o link da execução. Em instantes o PR aparece no lugar do botão.

!!! note "Para produção, o pedido gera uma candidata"
    O ambiente de produção nunca recebe uma promoção direta. O pedido abre a **candidata**
    (`hermes: candidata <N> para prod`), que precisa do aceite (UAT) e, depois, da aprovação do
    PR de produção. Veja [Aprovar uma produção](aprovar-producao.md). Para uma correção
    urgente, que não pode esperar a candidata, veja [Corrigir produção com hotfix](hotfix.md).

## Em nome de quem o portal pede

O botão **Promover** dispara o `hermes-promover.yml` com um token do GitHub. Qual token, depende
de como o portal foi configurado. Uma faixa no painel **Pode receber** mostra o modo em uso.

| Modo | Como ligar (no servidor do portal) | Quem aparece no PR |
|---|---|---|
| Login com GitHub (recomendado) | `HERMES_PORTAL_OAUTH_CLIENT_ID`, `HERMES_PORTAL_OAUTH_CLIENT_SECRET` e `HERMES_PORTAL_SESSION_SECRET` | Quem clicou |
| Token de serviço (só desenvolvimento) | `HERMES_PORTAL_DISPATCH_TOKEN`, um token com **Actions: write** | O dono do token |
| Token de leitura (só desenvolvimento, um único token) | `HERMES_PORTAL_DISPATCH_USES_READ_TOKEN=true` | O dono do `HERMES_PORTAL_TOKEN` |
| Nenhum dos anteriores | nada | O botão vira um link para o Actions |

!!! warning "Os modos de desenvolvimento não dizem quem clicou"
    Sem o login com GitHub, todo pedido sai em nome do mesmo token. Um portal de produção (app
    compilado) **recusa** os dois tokens de desenvolvimento e, com dados do GitHub, nem sobe sem login.

Repetir o `HERMES_PORTAL_TOKEN` em `HERMES_PORTAL_DISPATCH_TOKEN` não funciona: o portal ignora,
para que o token de leitura não passe a escrever sem querer. Quando você tem um token só, use a
opção explícita `HERMES_PORTAL_DISPATCH_USES_READ_TOKEN=true`.

## Passo a passo pelo Actions (sem portal)

1. No GitHub, abra a aba **Actions** do repositório e escolha **hermes-promover**.
2. Clique em **Run workflow**, deixe a branch na `main` (outra é recusada desde a v0.32.0) e
   preencha:
    - `ambiente`: o destino, por exemplo `homolog`;
    - `target`: deixe vazio para todos, ou escreva o ID do target;
    - `motivo`: o porquê.
3. Clique no botão verde **Run workflow**. O PR aparece na aba **Pull requests**.

## O que acontece com o PR que já estava aberto

Desde a v0.33.0, o PR novo **leva também os targets** do PR que ele substitui, mesmo que você peça um
target só. Nada some em silêncio: o que não vale mais aparece no PR em **Fora deste PR**, com o motivo.
Se o PR aberto já faz a mesma mudança, ele é mantido.

## Como saber que deu certo

- Existe um PR `hermes: promover <ambiente> (<sha7>)` (ou a candidata). A descrição tem o bloco
  **Pedida sob demanda por @você**, com o motivo. Sem o login com GitHub, aparece o dono do
  token do portal (veja [Em nome de quem o portal pede](#em-nome-de-quem-o-portal-pede)).
- O pedido aparece no painel **Promoções pendentes** da página inicial.
- Depois do merge, o portal mostra a versão nova na coluna do ambiente (monorepo › **Ambientes**). Com Argo CD, o pod
  novo sobe em cerca de um minuto.

## Problemas comuns

| O que aparece | O que fazer |
|---|---|
| `✗ rode a partir da branch padrão (main)` | Dispare de novo a partir da `main` |
| `nada a promover: homolog já tem os mesmos digests de dev` | Não há o que levar. A versão já está lá |
| `ambiente 'X' está congelado (ciclo.entrega.pausar)` | Descongele num PR próprio antes (veja [`ENV001`](../referencia/regras.md)) |
| `ambiente 'dev' não tem promove_de` | O primeiro ambiente só recebe build novo da `main`. Faça um PR com a mudança |
| `... (quarentena)` e `nada aberto` (código 3) | Um rollback rejeitou esse digest. Promova um build corrigido ou [libere-o](liberar-quarentena.md) |
| `target(s) sem imagem em dev: ...` | Esse target ainda não chegou na origem. Confira o ID do target |
| Portal: "Sua conta não tem acesso" | Sua conta não está na org ou nos times do portal. Veja [Ler o portal](ler-portal.md#quem-entra-e-o-que-ve) |
| Portal: "sem permissão" | Você precisa de escrita no repositório. Peça ao dono do time |
| Portal: "atualize o engine" | O repositório não tem o `hermes-promover.yml`. Atualize o engine (`hermes/v0.25.0` ou mais nova) |

Pedir duas vezes a mesma promoção não abre dois PRs: o Hermes atualiza o PR que já existe e
acrescenta você como quem pediu.
