# Novidades

O que mudou no Hermes, em linguagem simples. A lista técnica completa está no
`CHANGELOG.md` do engine (e nas Releases dele).

## v0.46 (dezembro de 2026)

Use a **v0.46.3**: as v0.46.1 a v0.46.3 trazem as correções abaixo.

### Subindo para a v0.46.x

- **A implantação que falhou aparece no PR.** Com `implantacao.confirmar` ligado, se o cluster não
  implantou, o comentário **Caminho até produção** mostra `dev ❌` (falhou) ou `dev ⚠️` (sem
  confirmação) e diz que nada segue até a correção. A dica manda reverter o PR de código que a
  promoção levou (botão *Revert* do GitHub, que agora passa no `CMT001`), não o commit da
  promoção.
- **Mesma imagem, sem versão nova.** Se a promoção para produção leva a mesma imagem (digest) da
  última versão do target, por exemplo depois de um revert, não sai tag nem Release.
- **Banco e prazo da confirmação.** O `Deployment` gerado pelo `hermes init` e pelo `hermes novo`
  vem com `progressDeadlineSeconds: 300`, para a falha do rollout com o Liquibase aparecer dentro
  do prazo. Repositório que já existe com banco: ponha esse campo no `base/deployment.yaml` ou
  `implantacao.prazo_minutos: 20`.
- **Motivos do plano sem jargão**, por exemplo "mudou um arquivo comum a todos os targets".
- **`hermes novo` sem `force`**: o repositório nasce com o `Initial commit` do GitHub e o conteúdo
  do Hermes num commit normal por cima.
- **Jobs mais rápidos**: o CLI do Dagger que o runner já tem é usado, em vez de baixar a cada job.
- **Cluster local sem App**: um relay com token posta os Deployments para o Hermes. Veja
  [Avisar o Hermes que a promoção foi implantada](guias/cluster-local.md#avisar-o-hermes-que-a-promocao-foi-implantada).
  Quando o seu CD postar os Deployments, ligue `implantacao.confirmar: true`.

### A governança não mexe no que não é dela

Numa org que já está em uso, o `.github` tem arquivos, proteções e environments de outras pessoas.
Agora o `hermes setup org` só propõe mudanças por PR, não toca em arquivo que não gerou, mantém os
revisores e as regras de environment que já existiam (e avisa) e mostra cada mudança com o valor
antigo e o novo antes de aplicar. A org também pode deixar a proteção do `.github` com ela
(`governanca.ruleset_org: false`). Veja [Configurar a org](operacao/configurar-org.md#org-nova-que-ja-esta-em-uso).

## v0.45 (dezembro de 2026)

### Cada repositório escolhe a merge queue

A merge queue era uma chave só da org: todos os repositórios com ela, ou todos sem. Agora o
`hermes.yml` de cada repositório diz `fila_de_merge: true` ou `false`, e o pedido de repositório
no portal pergunta. Dá para começar sem a fila e ligar depois, num PR que troca o valor. Sem o
campo, nada muda: vale a da org. Veja [Criar um repositório](guias/criar-repositorio.md#merge-queue-comecar-sem-e-ligar-depois).

## v0.44 (dezembro de 2026)

### A imagem leva o nome do repositório

Antes, a imagem de um target era `ghcr.io/acme/loja-api`: um nome só para a org inteira. Se outro
repositório também tivesse um target `loja-api`, os dois brigavam pelo mesmo pacote. Agora a
imagem é `<registry>/<repositório>/<target>`, por exemplo `ghcr.io/acme/loja/loja-api`, e o ID do
target só precisa ser único **dentro do seu repositório**.

Nos repositórios que já estão rodando, não há nada a mudar nos overlays: a próxima promoção grava
a imagem nova em `newName`, mantendo o nome que a base já usa. Quem cuida do cluster só precisa
dar leitura aos pacotes novos. Veja [Tags de imagem e Git](referencia/tags.md#nome-da-imagem).

## v0.43 (dezembro de 2026)

Use a **v0.43.1**: ela corrige o workflow do pedido de repositório, que o GitHub recusava na
v0.43.0.

### 1. Criar um repositório pelo portal

O portal ganhou os botões **Criar monorepo** e **Criar single repo**. Você preenche cinco passos
(produto, times, targets, segurança e revisão), e o pedido vira uma issue no `.github` da org. Um
admin da plataforma, que não seja você, aceita com `/aprovar`, e o Hermes cria o repositório:

```mermaid
flowchart LR
    A["Você pede<br/>no portal"] --> B["Issue com<br/>o plano"]
    B --> C["Um admin<br/>comenta /aprovar"]
    C --> D["Repositório criado,<br/>já seguro"]
    D --> E["PR de governança:<br/>merge liga o Hermes CI"]
```

O repositório já nasce no padrão: `hermes.yml`, `CODEOWNERS`, um app mínimo com teste e
`Dockerfile` seguro por target, Kustomize, banco (se você pediu), merge só por squash, push
protection e Dependabot. E vem com **skills de IA** (`AGENTS.md`, `CLAUDE.md`, skills do Claude
Code e instruções do Copilot), para que um assistente crie targets e migrações sem fugir do
padrão. Veja [Criar um repositório](guias/criar-repositorio.md).

### 2. O comentário do PR ficou mais fácil de ler

- Cada bloqueio sai em parágrafos, **O que aconteceu** e **Como corrigir**, e o trecho do log
  fica recolhido. Dá para ler no celular.
- A regra vem com nome e link: `TBD001` · branch longa leva direto à
  [seção dela](referencia/regras.md#tbd001) (quando a org preenche `identidade.documentacao`).
- Os gates aparecem com o nome que você vê no job: "Segredos: 2 achado(s) em `root`".
- Falha só de infraestrutura avisa: "Falha de infraestrutura, não é o seu código". Use
  *Re-run failed jobs*.
- O PR da candidata mostra a etiqueta real (`v0.4.0-rc.10`).

### 3. A migração roda mesmo quando só ela muda

Antes, uma promoção que trocava só a migração (a aplicação igual) podia não rodar no Argo CD. O
componente `liquibase` agora traz um **marcador** que avisa o Argo CD. Se o seu repositório usa
migrações, copie de novo o componente do engine; enquanto a cópia é antiga, o PR avisa com
[`DB007`](referencia/regras.md#db007). Veja
[O marcador da migração](guias/migracoes-de-banco.md#o-marcador-da-migracao).

### 4. Versões novas do Hermes saem mais rápido

O teste ponta a ponta do engine (E2E), que levava cerca de 40 minutos, não segura mais cada
versão. Cada versão nova é validada no **uso real**: os repositórios sandbox do anel 0 rodam um
ciclo completo (PR, entrega até produção, migração e rollback) antes de a versão chegar aos
outros anéis. Veja [Como uma versão do engine é lançada](operacao/versao-do-engine.md#como-uma-versao-do-engine-e-lancada).

## v0.42 (dezembro de 2026)

Quatro novidades. Para o dev, só a primeira aparece no dia a dia; as outras são da plataforma,
mas é bom saber que existem.

### 1. A migração do banco vai junto com a aplicação

Antes, alguém rodava o Liquibase à mão antes de cada implantação. Agora, se o seu target tem a
pasta `infra/database/liquibase/<target>/`, o Hermes:

- **confere no PR** se a migração é segura (avisos [`DB001` a `DB006`](referencia/regras.md#banco-de-dados));
- **empacota** as migrações numa imagem própria, `<target>-banco`, promovida junto com a
  aplicação: dev, homolog e produção rodam o mesmo SQL;
- deixa o **Argo CD rodar a migração antes** de a aplicação nova subir.

```mermaid
sequenceDiagram
    participant PR as PR de promoção
    participant Argo as Argo CD
    participant Job as Job PreSync (migração)
    participant Banco as Banco
    participant App as Aplicação
    PR->>Argo: merge: overlay com os dois digests
    Argo->>Job: antes de tudo, roda a migração
    Job->>Banco: liquibase update
    alt a migração deu certo
        Job-->>Argo: ok
        Argo->>App: sobe a versão nova
    else a migração falhou
        Job-->>Argo: falhou
        Note over Argo,App: a sincronização para aqui:<br/>a versão antiga continua no ar
    end
```

O que fazer: nada para continuar como está (as regras começam só avisando). Para usar, leia
[Migrações de banco](guias/migracoes-de-banco.md). A regra de ouro: **nunca edite um changeSet que
já rodou**, e apague coisas só na versão seguinte (expandir e contrair).

### 2. Quebra-vidro: a porta de emergência

Se o **próprio Hermes** cair e uma correção não puder esperar, um time pequeno de emergência pode
entrar na `main` sem PR. Todo uso abre uma issue de pós-mortem, com prazo de 4 horas para voltar ao
normal e 48 horas para explicar o que houve. Veja [Quebra-vidro](guias/quebra-vidro.md).

### 3. Versões novas do Hermes chegam por PR, em anéis

Ninguém mais precisa lembrar de atualizar o Hermes. Um robô abre no seu repositório o PR
`chore(hermes): engine hermes/vA → hermes/vB` quando chega a vez dele:

```mermaid
timeline
    title Quando a versão nova chega ao seu repositório (padrão)
    Dia da Release : anel 0 (sandboxes)
    + 3 dias úteis : anel 1 (times voluntários)
    + 5 dias úteis depois do anel 1 : anel 2 (todos)
```

O PR roda o seu CI com a versão nova e só troca as linhas da versão. Verde: faça o merge. Deu
problema: reverta o PR. Se um anel tiver problema, a plataforma segura os seguintes. Veja
[Atualizar a versão do engine](operacao/versao-do-engine.md#saida-em-aneis-hermes-bump).

### 4. Simular antes de mudar a configuração da org

O `hermes-org.yml` vale para todos os repositórios no merge. Agora, o PR que muda esse arquivo
ganha um comentário dizendo, repositório por repositório, quem **ficaria vermelho**, quem **muda
de comportamento** e o que fica mais frouxo ou mais rígido. Assim a plataforma não pega ninguém de
surpresa. Veja [`hermes org simular`](referencia/cli.md#hermes-org-simular).

### Na v0.42.1

Correções: o merge que liga o banco já constrói a imagem de migração; o `BLD001` da imagem de
migração explica o erro `403` (falta de acesso ao pacote `hermes-liquibase`); e a simulação da org
mostra o efeito de ligar o quebra-vidro.
