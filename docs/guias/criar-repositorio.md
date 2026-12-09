# Criar um repositório

Este guia cria um repositório **novo** pelo portal do Hermes. Você preenche um pedido em cinco
passos, um admin da plataforma aceita, e o Hermes cria o repositório já no padrão, seguro desde o
primeiro commit e pronto para o primeiro PR.

## Quando usar este guia

- O produto ou o serviço ainda não tem repositório.
- Você quer um monorepo (vários targets de um produto) ou um single repo (um app só).

Se o repositório já existe, use [Adotar um repositório](adotar-repositorio.md).

## O que você precisa antes

- [ ] **Ser membro da org** no GitHub e conseguir entrar no portal do Hermes. Não precisa ser
      admin: qualquer membro pode pedir.
- [ ] **Saber o nome do repositório.** Letras minúsculas, números e hífens (kebab-case). Num
      monorepo, o padrão recomendado é `<bu>-<vertical>-<produto>`, por exemplo
      `varejo-lojas-loja`.
- [ ] **Saber quais targets o repositório terá**: nome, stack (.NET, Java ou Angular) e se cada
      um tem banco de dados.
- [ ] **Os times do produto** no GitHub (o time dono, o lead e o release manager). Se ainda não
      existem, peça à plataforma; o pedido também funciona com os nomes padrão.

!!! note "A org precisa estar pronta"
    O pedido usa um workflow no repositório `.github` da org, que o `hermes setup org` instala na
    v0.43.1 ou mais nova. Se o botão do portal não aparece ou o pedido fica parado, pergunte ao
    time da plataforma.

## O caminho completo

```mermaid
sequenceDiagram
    actor Dev as Você
    participant Portal as Portal do Hermes
    participant Issue as Issue no .github
    participant Hermes as Hermes (workflow)
    actor Admin as Admin da plataforma
    participant Repo as Repositório novo
    Dev->>Portal: Criar monorepo / Criar single repo
    Dev->>Portal: preenche os 5 passos e clica "Pedir criação"
    Portal->>Issue: abre a issue "hermes: criar <nome>" com o pedido
    Hermes->>Issue: confere o pedido e publica o plano
    alt pedido com erro
        Hermes->>Issue: comenta o erro e põe a etiqueta "invalido"
        Dev->>Portal: corrige e edita o pedido
    end
    Admin->>Issue: lê o plano e comenta /aprovar
    Hermes->>Repo: cria o repositório com um commit só
    Hermes->>Repo: liga squash, push protection e Dependabot
    Hermes->>Issue: abre o PR de governança no .github
    Hermes->>Issue: comenta os links, põe "pronto" e fecha a issue
    Admin->>Issue: revisa e faz o merge do PR de governança
    Note over Repo: o ruleset da main, o Hermes CI obrigatório<br/>e os environments entram no repositório
```

## Passo a passo

### 1. Escolha o tipo

No portal, abra **Novo repositório** (na barra lateral) e escolha:

| Botão | Para quê |
|---|---|
| **Criar monorepo** | Vários targets de um produto (APIs, frontends, workers) num repositório só, cada um com a sua stack e o seu banco. Até 20 targets, com bounded contexts |
| **Criar single repo** | Um app só, na raiz do repositório (o target `root`). Para serviços pequenos e independentes |

### 2. Preencha os cinco passos

| Passo | O que você escolhe |
|---|---|
| 1. Produto | Nome do repositório, nome do produto, uma linha de descrição e a visibilidade: **privado** (recomendado) ou **interno** (toda a org lê o código). Público não é oferecido. Numa org no plano **Free**, privado e interno ficam sem ruleset, fila de merge e environments: o resultado do pedido avisa, e o repositório precisa virar público para o Hermes CI ser obrigatório |
| 2. Times | O time dono (squad), o lead e o release manager. Em branco, o Hermes usa `squad-<produto>`, `squad-<produto>-lead` e `squad-<produto>-release-manager` |
| 3. Targets (monorepo) ou Stack (single) | Para cada target: categoria (`backend`, `frontend` ou `services`), nome, bounded context (opcional), stack, se tem banco e a porta HTTP. O portal mostra, ao vivo, o ID e a pasta de cada target |
| 4. Segurança | O nível (`bronze`, `silver` ou `gold`) e o modo: **avisar** (o gate que falha vira aviso no PR) ou **bloquear**. Segredos sempre bloqueiam. Na dúvida, fique com `bronze` e avisar. E a **merge queue**: a padrão da org, ligada ou desligada por enquanto (veja abaixo) |
| 5. Revisão | Confira tudo, veja a prévia dos arquivos e clique em **Pedir criação** |

O ID de cada target segue o [padrão de monorepo](../comece-aqui/padroes.md): sem bounded
context, a pasta é `apps/<categoria>/<nome>/` e o ID é `<nome>`; com bounded context, a pasta é
`apps/<categoria>/<bc>/<nome>/` e o ID é `<bc>-<nome>`. Angular não tem banco.

O ID também é o nome da imagem, junto com o nome do repositório:
`<registry>/<repositório>/<ID>` (por exemplo `ghcr.io/acme/loja/loja-api`). Por isso ele só
precisa ser único **no repositório**: outro repositório da org pode ter um target com o mesmo ID
(desde a v0.44.0; até a v0.43 o Hermes recusava um ID que já era imagem de outro repositório).

### 3. Acompanhe o pedido

O portal abre, no repositório `.github` da org, a issue `hermes: criar <nome>`, com um resumo e o
pedido em JSON. Em **Novo repositório → Ver os pedidos** você acompanha o estado:

| Estado no portal | Etiqueta na issue | O que quer dizer |
|---|---|---|
| Aguardando aceite | `hermes-novo-repo` | O Hermes publicou o plano. Falta um admin aceitar |
| Pedido inválido | `invalido` | O Hermes achou um erro. O motivo está no comentário. Edite o pedido na issue: a edição que corrige tira a etiqueta |
| Criando | `aprovado`, `criando` | Um admin aceitou e o Hermes está criando |
| Pronto | `pronto` | O repositório existe. A issue fecha com os links |
| Recusado | `recusado` | Um admin recusou, com o motivo num comentário |

O plano mostra os arquivos que serão criados, o que fica protegido e o PR de governança.

### 4. O aceite de um admin

Um **admin da plataforma** (a lista `administradores` do
[`hermes-org.yml`](../referencia/hermes-org-yml.md)) lê o plano e comenta na issue:

- `/aprovar` para criar;
- `/recusar <motivo>` para recusar (a issue fecha com o motivo).

Quatro olhos: **quem pediu não aceita o próprio pedido**, mesmo sendo admin. Quem pediu é sempre o
autor da issue (o Hermes ignora o campo `pedido_por` escrito no corpo). Se alguém que não é admin
comenta `/aprovar`, o Hermes responde com a lista de admins e nada muda.

### 5. O repositório é criado

Depois do `/aprovar`, o Hermes, com a App Hermes Governança:

1. cria o repositório (privado ou interno), já com merge só por squash;
2. grava **um commit só** na `main`: `chore: repositório criado pelo Hermes`;
3. liga secret scanning com push protection e os alertas e correções do Dependabot;
4. abre, no `.github`, o **PR de governança**, que acrescenta o repositório a
   `governanca.repositorios` do `hermes-org.yml`;
5. comenta na issue os links do repositório e do PR, põe `pronto` e fecha a issue.

Se algo falhar no meio, o erro vai para a issue. Um novo `/aprovar` continua de onde parou, e o
Hermes nunca sobrescreve um repositório que ele não criou.

### Merge queue: começar sem e ligar depois

A merge queue faz o GitHub testar a `main` atual com o seu PR antes do merge, um PR por vez. Ela
protege quando muitos PRs entram ao mesmo tempo, mas cada PR roda o CI duas vezes. Um time
começando pode pedir o repositório com ela **desligada por enquanto**. O pedido grava no
`hermes.yml`:

```yaml
fila_de_merge: false
```

Para ligar depois, troque para `true` num PR. A governança da org aplica no dia seguinte (ou na
hora, se alguém da plataforma rodar o workflow `hermes-governanca` do `.github`). Com **padrão da
org**, o `hermes.yml` não diz nada e vale a escolha da org. A org pode tirar essa escolha dos
repositórios (`governanca.fila_de_merge_no_repo: false`). O squash vale sempre, com ou sem fila.

### 6. O merge do PR de governança

O merge desse PR é o passo final. A governança diária aplica no repositório novo o ruleset da
`main` com o check **Hermes CI** obrigatório, a fila de merge (se escolhida) e os environments, e o repositório
aparece no portal. Até esse merge, valem só o push protection, o squash e a permissão-base da
org. Por isso, faça o merge logo.

## O que vem no repositório

| O quê | Arquivos |
|---|---|
| Configuração do Hermes | `hermes.yml` (com smoke em `/health` para cada target e, com banco, a imagem base das migrações), os callers em `.github/workflows/` e `.hermes/waivers.yml` |
| Donos do código | `.github/CODEOWNERS` no padrão de monorepo: a squad em `/apps/`, o time de banco em `/infra/database/`, SRE em `/infra/kubernetes/`, o release manager em `/infra/releases/` e o lead em `/hermes.yml`, `/.github/` e `/docs/adr/`. No single repo, a squad é dona de tudo |
| Cada target | Um app mínimo com teste que responde `GET /health` (.NET 8, Java 21 ou Angular), um `Dockerfile` seguro (usuário não root, imagem base com tag fixa, `HEALTHCHECK`) e o Kustomize: `base/` e os overlays `dev` e `homolog` (o de `prod` nasce na primeira promoção para produção, já com o digest) |
| Banco (se pediu) | O changelog do Liquibase vazio em `infra/database/liquibase/<ID>/` e o componente `liquibase` (com o [marcador](migracoes-de-banco.md#o-marcador-da-migracao)) em dev e homolog. Em prod, ele entra depois da primeira promoção |
| Para trabalhar no dia a dia | `Makefile` (`make local-up`, `test`, `plan`, `doctor`...), `compose.yaml`, Dev Container, `README.md`, `catalog-info.yaml` (Backstage), a ADR 0001, `.gitignore`, `.editorconfig` e `.dockerignore` |
| Dependências | `.github/dependabot.yml`: cada stack, `docker` e `github-actions`, toda semana, esperando 7 dias por uma versão nova antes de propor |

### Segurança desde o primeiro commit

| Proteção | Quando liga |
|---|---|
| Merge só por squash (um commit por PR) | Na criação |
| Secret scanning com push protection (o GitHub recusa o push com segredo) | Na criação |
| Alertas e correções do Dependabot | Na criação |
| CODEOWNERS | No primeiro commit |
| Ruleset da `main`, Hermes CI obrigatório, fila de merge e environments | No merge do PR de governança |

### Skills de IA

O repositório já vem com instruções para assistentes de IA (Claude Code, Copilot e outros), para
que um agente crie targets e migrações **sem fugir do padrão**. As regras são escritas uma vez e
entram em todos os arquivos:

| Arquivo | Para quê |
|---|---|
| `AGENTS.md` | A fonte única: targets, padrão de pastas, comandos, regras (título do PR, branch curta, PR pequeno, nada de segredo), banco (expandir e contrair) e quem é dono de quê |
| `CLAUDE.md` | Importa o `AGENTS.md` e acrescenta o que é só do Claude Code |
| `.claude/skills/` | As skills `novo-target` e `novo-bounded-context` (só no monorepo), `nova-migracao` e `revisar-antes-do-pr` |
| `.github/copilot-instructions.md` e `.github/instructions/` | As mesmas regras para o Copilot, também por stack, Kubernetes e banco |

## Como saber que deu certo

- A issue do pedido está fechada, com a etiqueta `pronto` e os links do repositório e do PR de
  governança.
- O PR de governança foi mergeado no `.github`.
- O repositório aparece no portal.
- O primeiro PR que você abrir roda o **Hermes CI**. Siga o [seu primeiro dia](../comece-aqui/primeiro-dia.md).

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| Etiqueta `invalido` e um erro no comentário | O pedido não passou no contrato: nome fora do padrão, ID repetido, Angular com banco... | Leia o erro, edite o pedido na issue (o bloco JSON) e salve. O Hermes confere de novo |
| `/aprovar` respondido com a lista de admins | Quem comentou não está em `administradores`, ou é o autor do pedido | Peça a outro admin da plataforma |
| A issue ficou sem comentário do Hermes | O workflow `hermes-novo-repo` não está no `.github`, ou está na v0.43.0 (que o GitHub recusava) | Peça à plataforma para rodar o `hermes setup org` com o `engine.ref` na v0.43.1 ou mais nova |
| O PR de governança cita times que não existem | Os times do `CODEOWNERS` ainda não foram criados na org | Peça à plataforma para criar os times antes do merge |
| A criação falhou no meio | Falha do GitHub ou de permissão; o motivo está na issue | Um admin comenta `/aprovar` de novo: o Hermes continua de onde parou |

## Sem o portal

Dá para pedir sem o portal: abra à mão, no `.github` da org, uma issue com o título
`hermes: criar <nome>` e o pedido num bloco ```` ```json ````. O formato do pedido e o comando
`hermes novo`, para criar ou testar localmente, estão em
[Pedido de repositório (`hermes novo`)](../referencia/novo-repositorio.md). A decisão completa
está na [ADR 0038](../explicacao/adrs.md).
