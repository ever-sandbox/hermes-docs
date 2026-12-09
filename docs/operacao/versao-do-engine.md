# Atualizar e voltar a versão do engine

## Quando usar

- Saiu uma versão nova do engine e você vai levá-la aos repositórios.
- A versão nova deu problema e você quer voltar.

## O que você precisa

- [ ] As notas da versão (as Releases do engine).
- [ ] Permissão para abrir PR nos repositórios e no `.github`.

!!! info "Cada repositório tem a sua versão"
    A versão fica fixa em cada repositório (`hermes.yml` e callers). A da org (`engine.ref` no
    `hermes-org.yml`) vale para o `hermes init` e para a governança diária. Por isso dá para
    atualizar um repositório por vez.

## A ordem que importa

Os arquivos são lidos em modo **estrito**: um engine antigo recusa um campo que não conhece.

```mermaid
flowchart LR
    A["1. Um repositório piloto"] --> B["2. Os outros, um a um"]
    B --> C["3. engine.ref da org"]
    C --> D["4. Campos novos no hermes-org.yml"]
```

Nunca publique um campo novo no `hermes-org.yml` (passo 4) antes do passo 2 terminar: o CI de todo
repositório atrasado para.

## Passo a passo: atualizar

1. **No repositório piloto**, num PR só com isto:
    - `engine.ref` no `hermes.yml`;
    - a tag no `uses:` **e** o `engine-ref` dos três callers (os três valores iguais);
    - as linhas novas dos callers. Veja a tabela em
      [Workflows e caller](../referencia/workflows.md#caller-do-repositorio).
2. Rode `hermes doctor` com o CLI na versão nova e faça o merge.
3. **Acompanhe uma entrega completa** até homolog no piloto.
4. Repita nos outros repositórios.
5. Suba o `engine.ref` do `hermes-org.yml` e rode `hermes setup org acme --config hermes-org.yml --apply`.
6. Só então use os campos novos na org.

### Subindo para a v0.46.x

Use a **v0.46.3**. Os callers **não mudam**: só a versão. As v0.46.1 a v0.46.3 são correções e
ajustes do ciclo real; nenhum campo novo no `hermes.yml` nem no `hermes-org.yml`.

| O que muda | O que fazer |
|---|---|
| `hermes novo --apply` cria o repositório com auto-init e põe o conteúdo num commit normal, sem `force` na `main` (v0.46.1) | Nada. O repositório novo passa a ter dois commits (`Initial commit` e o do Hermes) |
| O engine audita o próprio quebra-vidro (v0.46.1) | Nada: só muda o repositório do engine |
| O CLI do Dagger do runner é usado quando tem a mesma versão que o engine fixa, em vez de baixar a cada job (v0.46.2) | Nada. Em runner próprio, deixe o `dagger` dessa versão no `PATH` para economizar o download |
| Motivos do plano em português simples ("mudou um arquivo comum a todos os targets", "ainda não chegou a dev") (v0.46.2) | Nada |
| Com `implantacao.confirmar`, o **Caminho até produção** mostra `❌`/`⚠️` no ambiente que não implantou, e a dica do `DPL001` e do `TBD003` aponta o PR de código para reverter (v0.46.3) | Nada |
| O botão *Revert* do GitHub passa no `CMT001` (v0.46.3) | Nada |
| Sem tag nem Release quando a imagem de produção é a mesma (digest) da última versão do target (v0.46.3) | Nada |
| O `Deployment` que o `hermes init` e o `hermes novo` geram vem com `progressDeadlineSeconds: 300` (v0.46.3) | Repositório que já existe, com banco (Liquibase) e `implantacao.confirmar: true`: ponha `progressDeadlineSeconds: 300` no `base/deployment.yaml` de cada target, ou `implantacao.prazo_minutos: 20` |
| Cluster local sem App: relay com token (`CD_GITHUB_TOKEN`) posta os Deployments (v0.46.3) | Nada. Veja [Avisar o Hermes que a promoção foi implantada](../guias/cluster-local.md#avisar-o-hermes-que-a-promocao-foi-implantada) |

Com o CD postando os Deployments, ligue `implantacao.confirmar: true` (no `hermes.yml` ou na org).

### Subindo para a v0.46.0

Os callers **não mudam**: só a versão. A novidade é o `hermes setup org` que não apaga nem
sobrescreve o que não criou (útil numa org que já está em uso, veja
[Configurar a org](configurar-org.md#org-nova-que-ja-esta-em-uso)).

| O que muda | O que fazer |
|---|---|
| Arquivos do `.github` sempre por PR; arquivo que o Hermes não gerou vira `pendente` | Nada. Faça o merge do PR `hermes/governanca` quando ele aparecer |
| Revisores e espera dos environments `hermes-governanca`/`hermes-entrega` ficam (com aviso); só sai regra de branch do Hermes | Nada. Se o aviso aparecer, um admin tira os revisores |
| `governanca.ruleset_org` no `hermes-org.yml` (padrão `true`) | Só se a org quiser proteger o `.github` do jeito dela: `false`, depois que todos os repositórios estiverem na v0.46.0 |
| Simulação e resumo da governança com antes → depois | Nada |

### Subindo para a v0.45.0

Os callers **não mudam**: só a versão. A novidade é a fila de merge por repositório
([ADR 0040](../explicacao/adrs.md)).

| O que muda | O que fazer |
|---|---|
| `fila_de_merge` no `hermes.yml` liga ou desliga a fila daquele repositório; sem o campo, vale a da org | Nada. Para usar: suba a org (`engine.ref` do `hermes-org.yml`, que roda a governança) e o repositório para a v0.45.0 e acrescente o campo. Antes disso, o contrato recusa o campo |
| `governanca.fila_de_merge_no_repo` no `hermes-org.yml` (padrão `true`) | Só se a org quiser manter a decisão: `false`, depois que todos os repositórios estiverem na v0.45.0 |
| Pedido de repositório (portal) pergunta a merge queue | O portal precisa da org na v0.45.0: o `hermes novo` de antes recusa o campo |

### Subindo para a v0.44.0

Os callers **não mudam**: só a versão. A novidade é o nome das imagens, que passa a levar o nome
do repositório ([ADR 0039](../explicacao/adrs.md), [Tags de imagem e Git](../referencia/tags.md#nome-da-imagem)).

| O que muda | O que fazer |
|---|---|
| A imagem de cada target é `<registry>/<repositório>/<target>` (e `<registry>/<repositório>/<target>-banco`); o ID só precisa ser único no repositório | Nada nos overlays: a próxima promoção mantém o `name` que a base usa e grava a imagem nova em `newName`. Dê ao *pull secret* do cluster leitura nos pacotes novos do GHCR (um por imagem) |
| O primeiro build na `main` depois da atualização publica no pacote novo | Ele reconstrói cada target uma vez (o cache é por nome de imagem) |
| `HERMES_REGISTRY` é só a raiz do registry | Apague a variable `HERMES_REGISTRY` de repositório que a usava como prefixo próprio (`ghcr.io/<org>/<repositório>`): com ela, o nome do repositório sai duas vezes |
| O `hermes novo` não recusa mais um ID que já é imagem de outro repositório | Nada |

Para voltar à v0.43.4, reverta o PR da atualização inteiro. Os overlays que já ganharam `newName`
continuam rodando (o Kustomize usa o `newName`), mas a v0.43 não lê esse campo: a próxima
promoção dela regrava a entrada com o nome antigo e um build novo.

### Subindo para a v0.43 (v0.43.1)

Nos repositórios, os callers de CI, promoção e rollback **não mudam**: só a versão (a tag no
`uses:`, o `engine-ref` e o `engine.ref` do `hermes.yml`). Use a v0.43.1: na v0.43.0, o workflow
do pedido de repositório era recusado pelo GitHub e nenhum pedido era validado. A novidade é
criar repositórios pelo portal
([ADR 0038](../explicacao/adrs.md), guia [Criar um repositório](../guias/criar-repositorio.md)).
Resumo em linguagem simples: [Novidades](../novidades.md).

| O que muda | O que fazer |
|---|---|
| Comando `hermes novo`: cria um repositório inteiro, já no padrão e seguro desde o primeiro commit | Nada nos repositórios que já existem |
| Pedido de repositório por issue no `.github` (botões "Criar monorepo" e "Criar single repo" do portal), aceito por um admin com `/aprovar` | Admins da org: rode o `hermes setup org` com o `engine.ref` na v0.43.1 (ou espere a governança diária). Ele instala o caller `hermes-novo-repo.yml` no `.github` e cria as etiquetas do pedido. Confira `administradores` no `hermes-org.yml` e o environment `hermes-governanca` com a chave da App. Se você instalou o caller na v0.43.0, troque a versão nele para a v0.43.1 |
| Regra nova `DB007` (`warn`): cópia antiga do componente `liquibase`, sem o marcador que faz o Argo CD rodar a migração quando só ela muda | Quem usa migrações de banco: copie de novo `components/liquibase/` do engine para `infra/kubernetes/components/liquibase/`. Veja [DB007](../referencia/regras.md#db007) |
| Comentário do PR: cada bloqueio em parágrafos ("O que aconteceu", "Como corrigir"), o trecho do log recolhido, a regra com nome e link (`TBD001` · branch longa) e os gates com o nome que você lê no job | Nada. Para o link da regra levar a esta documentação, preencha `identidade.documentacao` no `hermes-org.yml` |

Para voltar à v0.42.1, reverta o PR da atualização inteiro, como sempre. No `.github`, o caller
`hermes-novo-repo.yml` pode ficar: sem a v0.43, ninguém o usa.

### Subindo para a v0.42 (v0.42.1)

Os callers de CI, promoção e rollback **não mudam**: só a versão (a tag no `uses:`, o
`engine-ref` e o `engine.ref` do `hermes.yml`). Use a v0.42.1, que corrige o primeiro merge com
banco e a simulação da org. A partir desta versão, a troca de versão pode chegar **sozinha, por
PR**, com o [`hermes bump`](#saida-em-aneis-hermes-bump). As novidades são as migrações de banco
([ADR 0037](../explicacao/adrs.md))
e o ciclo de vida do próprio Hermes
([ADR 0036](../explicacao/adrs.md)).
Resumo em linguagem simples: [Novidades](../novidades.md).

| O que muda | O que fazer |
|---|---|
| Regras novas `DB001`–`DB006` para migrações do Liquibase em `infra/database/liquibase/<target>/`. Entram em **`warn`** | Nada para começar. Veja [Regras: Banco de dados](../referencia/regras.md#banco-de-dados) |
| Imagem de migração `<registry>/<target>-banco`, construída e promovida junto com a aplicação | Para ligar, defina `banco.imagem_base` no `hermes-org.yml` (depois que todos os repositórios estiverem na v0.42). Torne o pacote `hermes-liquibase` legível pelos repositórios. Veja [Migrações de banco](../guias/migracoes-de-banco.md) |
| Blocos novos no `hermes-org.yml`: `hermes` (anéis), `banco` e `governanca.quebra_vidro` | Só use **depois** que todos os repositórios estiverem na v0.42 (contrato estrito) |
| Comando `hermes bump`: PRs de versão do engine em anéis | Opcional: o workflow `hermes-bump` no `.github`. Veja [abaixo](#saida-em-aneis-hermes-bump) |
| Comando `hermes org simular` e o check no PR do `.github` que muda o `hermes-org.yml` | Opcional: o caller `hermes-org-simular.yml` no `.github`. Veja [CLI](../referencia/cli.md#hermes-org-simular) |
| Quebra-vidro: bypass de emergência auditado | Opcional. Veja [Quebra-vidro](../guias/quebra-vidro.md) |

Para voltar à v0.41.0, reverta o PR da atualização. Antes, tire do `hermes-org.yml` e dos
`hermes.yml` os blocos `hermes`, `banco` e `governanca.quebra_vidro` (a v0.41.0 não os conhece).

### Subindo para a v0.41.0

Nenhuma configuração obrigatória. Os callers **não mudam**: só a versão (a tag no `uses:`, o
`engine-ref` e o `engine.ref` do `hermes.yml`). Atualize os repositórios e o `engine.ref` da org
na ordem de sempre. A novidade são as **garantias trunk-based e as métricas DORA**
([ADR 0035]({hermes_github}/hermes-engine/blob/main/docs/adr/0035-garantias-trunk-based.md)).
O que muda:

| O que muda | O que fazer |
|---|---|
| Três regras novas no job **Política**, só em PR para a branch padrão: `TBD001` (branch com mais de 3 dias), `TBD002` (PR com mais de 400 linhas) e `TBD003` (PR que não é `fix`/`revert` com a `main` vermelha). Entram em **`warn`**: ⚠ no comentário do PR, sem reprovar | Nada para começar. Avise os times: o aviso aparece já no primeiro PR. Veja [Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md#avisos-trunk-based-tbd001-tbd002-e-tbd003) e [feature flags](../guias/feature-flags.md) |
| Bloco novo `trunk` no `hermes-org.yml` e no `hermes.yml` (`modo`, `branch_idade_max_dias`, `pr_linhas_max`, `ignorar`, `main_vermelha`). Afrouxar no `hermes.yml` pede um aprovador da org (`GOV010`) | Só use **depois** que todos os repositórios estiverem na v0.41.0 (contrato estrito). Veja [`trunk`](../referencia/hermes-org-yml.md#trunk) |
| Waivers novos por nome: `branch-longa`, `pr-grande` e `main-vermelha`, sem `alvo` | Nada. Veja [Pedir um waiver](../guias/waivers.md#garantias-trunk-based) |
| Comando novo `hermes metricas` e job **métricas** no push da `main`, fora do veredito, com o artefato `hermes-metricas` que o portal mostra em `/metricas` | Nada. Depois de uns 30 dias, use o "teriam bloqueado" para decidir o `block`. Veja [Métricas (DORA)](../guias/metricas.md) |
| O aviso de falha na `main` no Teams ganha os campos **Commit** (o que deixou a `main` vermelha) e **Para destravar** (`git revert <sha>` num PR `revert: ...`, ou um PR `fix: ...`) | Nada. Veja [Receber avisos no Teams](../guias/teams.md#o-que-e-avisado) |

Para voltar à v0.40.0, reverta o PR da atualização inteiro, como sempre. Antes, tire o bloco
`trunk` do `hermes-org.yml` e dos `hermes.yml` (a v0.40.0 não o conhece) e os waivers
`branch-longa`, `pr-grande` e `main-vermelha` (na v0.40.0 eles não dispensam nada).

### Subindo para a v0.40.0

Nenhuma configuração nova. Os callers **não mudam**: só a versão (a tag no `uses:`, o `engine-ref`
e o `engine.ref` do `hermes.yml`). Atualize os repositórios e o `engine.ref` da org na ordem de
sempre. A novidade é a **promoção legível, com os 5 PRs**
([ADR 0034]({hermes_github}/hermes-engine/blob/main/docs/adr/0034-promocao-legivel.md)).
O que muda:

| O que muda | O que fazer |
|---|---|
| O PR de código ganha o comentário **Caminho até produção**, que a entrega atualiza a cada etapa: `código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○`, a versão de cada target e o próximo passo (o PR e quem age). Só nos PRs que entraram por squash com `(#N)` no assunto e mudaram um target com imagem. Nunca para a entrega | Nada. Avise os times: é o lugar para ver onde a mudança está. Veja [o ciclo](../comece-aqui/o-ciclo.md#onde-esta-a-minha-mudanca) |
| O título dos PRs do Hermes ganha um fim com a etapa e as versões: `hermes: promover homolog (abc1234) · etapa 3/5 · loja-api 1.3.2 → 1.4.0`. O começo não muda | Se algum script, filtro ou regra seu compara o título **inteiro e exato** de um PR do Hermes, passe a comparar só o começo (`hermes: promover homolog (abc1234)`). Busca por `hermes:` continua igual |
| O corpo dos PRs de promoção mostra a linha **Caminho (etapa N/5)**, a versão de antes e a de agora (`1.3.2 → 1.4.0`) e a tabela **O que acontece**: quem aprova, o que vem depois do merge e como voltar atrás | Nada |
| Comando novo `hermes ambientes [--repo DIR] [--json]`: a versão e o digest de cada target por ambiente e, com token, os PRs que esperam alguém | Nada. Use quando quiser. Veja [`hermes ambientes`](../referencia/cli.md#hermes-ambientes) |

Para voltar à v0.39.0, reverta o PR da atualização inteiro, como sempre. Os comentários de caminho
já escritos ficam nos PRs, mas param de ser atualizados.

### Subindo para a v0.39.0

Nenhuma configuração nova. Os callers **não mudam**: só a versão (a tag no `uses:`, o `engine-ref`
e o `engine.ref` do `hermes.yml`). Atualize os repositórios e o `engine.ref` da org na ordem de
sempre. A regra nova é **versão é conteúdo, imagem é digest**
([ADR 0033]({hermes_github}/hermes-engine/blob/main/docs/adr/0033-versao-e-conteudo.md)).
O que muda:

| O que muda | O que fazer |
|---|---|
| Mudou arquivo do target (fora a documentação), a versão sobe **pelo menos PATCH**, mesmo com `chore:`, `build:` ou `ci:`. O rodapé `Versao: <alvo>=nenhuma` não segura mais a versão de um target cujo arquivo mudou | Nada no repositório. Avise os times: um `chore:` no `Dockerfile` agora gera versão nova e Release. Veja [SemVer por target](../explicacao/semver-por-target.md) |
| Imagem reconstruída com o **mesmo conteúdo** (imagem base nova, cache perdido) vai para produção com a mesma versão, sem tag nem Release novos. O digest novo fica no `hermes-origem.yaml`. Não há mais tag `<alvo>/vX.Y.Z+build.N` nem Release de reconstrução | Nada. As tags e Releases `+build` já criados ficam |
| Conteúdo novo com uma versão já liberada recebe, na liberação, a **próxima versão livre**, com tag e Release próprios. O aviso `REL003` passa a aparecer só nesse caso; o mesmo conteúdo vira uma linha informativa no PR | Nada. Avise QA e aprovadores: a versão final pode ser maior que a da candidata. Veja [REL003](../guias/diagnosticar-hermes-ci.md#rel003-a-versao-ja-foi-liberada) |
| Menos etiquetas na imagem. Para pessoas: `vX.Y.Z-rc.N` (candidata) e `vX.Y.Z` (liberada). Internas: `sha-<12>` e `hash-<40>`. Saem `X.Y.Z-build.<execução>.<sha7>`, `rc.N` sozinho (fica só em target sem versão) e `vX.Y.Z_build.N` | Se algum script seu usa `X.Y.Z-build...`, `rc.N` ou `_build.N`, troque pelo digest, por `sha-<12>` ou por `vX.Y.Z-rc.N`. As etiquetas antigas continuam no registry. Veja [tags de imagem e Git](../referencia/tags.md) |

Para voltar à v0.38.2, reverta o PR da atualização inteiro, como sempre. As tags criadas pela
v0.39.0 são tags de versão normais (`<alvo>/vX.Y.Z`) e continuam valendo.

### Subindo para a v0.38.2

Nenhuma configuração nova. Os callers **não mudam**: só a versão (a tag no `uses:`, o `engine-ref`
e o `engine.ref` do `hermes.yml`). **Pule a v0.38.0**: a tag saiu anotada e nenhum job consegue
baixar o engine. Pule também a v0.38.1: no nível `wood`, o push da `main` não entregava (assinatura e entrega eram puladas porque o nível pula SAST, SCA e SBOM). Use a v0.38.2. O que muda:

| O que muda | O que fazer |
|---|---|
| Cada gate roda no seu job (`hermes / Política`, `hermes / Segredos`, `hermes / Build e testes`...), com resumo, log inteiro e anotações na linha do arquivo. O job `plano e gates` não existe mais ([ADR 0032]({hermes_github}/hermes-engine/blob/main/docs/adr/0032-um-job-por-gate.md)) | Nada. O check obrigatório continua `Hermes CI`. Se alguma automação sua esperava o job `plano e gates` ou o artefato só dele, use o artefato `hermes-report` (mesmo contrato). Veja [Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md) |
| O status `Hermes CI` diz o gate e a regra (`1 gate falhou: Segredos (SEC001)`) e fica *pending* quando só falta aprovação (PRD001, ACE001, HOT006, GOV010) | Nada: o merge continua bloqueado até o `success` |
| Mais jobs por execução: cada um sobe o próprio Dagger (cerca de 30 a 60 s a mais por job, em paralelo) | Se a org usa runner próprio ou tem limite de minutos, acompanhe o consumo na primeira semana |

Para voltar à v0.37.0, reverta o PR da atualização inteiro, como sempre.

### Subindo para a v0.37.0

Nenhuma configuração nova. Os callers **não mudam**: só a versão (a tag no `uses:`, o `engine-ref`
e o `engine.ref` do `hermes.yml`). Atualize os repositórios e o `engine.ref` da org na ordem de
sempre. O que muda:

| O que muda | O que fazer |
|---|---|
| Imagem reconstruída sem subir a versão (só `chore:`) agora ganha tag `<alvo>/vX.Y.Z+build.N`, etiqueta `vX.Y.Z_build.N` na imagem e Release próprio. Antes ia para produção sem tag nem Release. O aviso `REL003` passa a dizer o número da reconstrução | Nada. A tag original não muda e as tags `+build` não contam na próxima versão. Se alguma automação sua lê as tags do repositório, confira se ela aceita o `+build.N`. Veja [SemVer por target](../explicacao/semver-por-target.md#a-versao-ja-existe-o-aviso-rel003) |

Para voltar à v0.36.0, reverta o PR da atualização inteiro, como sempre. As tags e Releases
`+build` já criados ficam.

### Subindo para a v0.36.0

Nenhuma configuração nova. Os callers **não mudam**: só a versão (a tag no `uses:`, o `engine-ref`
e o `engine.ref` do `hermes.yml`). Atualize os repositórios e o `engine.ref` da org na ordem de
sempre. O que muda:

| O que muda | O que fazer |
|---|---|
| Aviso novo `REL003` na candidata e no PR de produção: a versão do target já foi liberada com outro conteúdo (imagem nova só com `chore:`), e ele vai para produção sem tag nem Release. Antes, isso só aparecia no log depois do merge em produção | Nada. Não bloqueia. Avise QA e aprovadores: se quiserem versão nova, o próximo PR do target usa `fix:` ou `feat:`. Veja [REL003](../guias/diagnosticar-hermes-ci.md#rel003-a-versao-ja-foi-liberada) |
| O Hermes apaga as branches `hermes/promover-...` e `hermes/candidata-...` que sobraram de PRs já fechados ou mergeados, na entrega de cada família. Branch de PR aberto nunca | Nada. Na primeira entrega depois de atualizar, as branches antigas somem. Veja [Branches que sobram](../explicacao/promocao-por-pr.md#branches-que-sobram) |
| Os workflows do engine usam actions que rodam em Node 24 | Nada nos callers. Com runner próprio (self-hosted), confira se ele é recente o bastante para actions em Node 24 |

Para voltar à v0.35.0, reverta o PR da atualização inteiro, como sempre. Não há campo novo na org.

### Subindo para a v0.35.0

Uma linha nova **obrigatória** no caller; o resto é opcional. Atualize os repositórios e o
`engine.ref` da org na ordem de sempre.

```mermaid
flowchart LR
    A["1. deployments: read<br/>no caller, com a versão"] --> B["2. Repositórios e engine.ref"]
    B --> C["3. Opcional: CD postando<br/>GitHub Deployments"]
    C --> D["4. Opcional: implantacao<br/>no hermes.yml ou na org"]
```

| O que muda | O que fazer |
|---|---|
| O job de entrega lê os GitHub Deployments | Acrescente `deployments: read` em `permissions` do caller de CI (`hermes.yml`), **no mesmo PR** da versão. Sem ela, o GitHub **recusa iniciar** o workflow, mesmo com a confirmação desligada. O `hermes doctor` acusa. Nos callers de promover e rollback, nada |
| Campo novo `implantacao: {confirmar, prazo_minutos}` na org, em `ciclo.implantacao` e em cada ambiente | Opcional e desligado por padrão: nada muda até você ligar. Veja [`ciclo.implantacao`](../referencia/hermes-yml.md#cicloimplantacao) |
| Com a confirmação ligada, o Hermes espera o CD antes do smoke, do próximo passo e da Release | Só ligue depois que o CD postar os Deployments: senão toda promoção para com `DPL001`. Veja [Avisar o Hermes com o Argo CD](../guias/cluster-local.md#avisar-o-hermes-que-a-promocao-foi-implantada) |
| Desligar a confirmação num ambiente que a tinha afrouxa o ciclo | Pede um aprovador da org no PR (`GOV010`) |
| Limite de taxa da API do GitHub | Nada. O Hermes espera o que o GitHub pede (até 2 minutos por vez) e repete, inclusive escritas; acima disso, falha na hora |

**Campo novo na org por último.** Só publique `implantacao` no `hermes-org.yml` depois que **todos**
os repositórios estiverem na v0.35.0: um engine antigo recusa o campo e o CI para.

Para voltar à v0.34.0, tire `implantacao` do `hermes-org.yml` (se publicou) e dos `hermes.yml`, depois
reverta o PR da atualização inteiro. A linha `deployments: read` pode ficar: não atrapalha a versão
anterior.

### Subindo para a v0.34.0

Nenhuma configuração nova é exigida. Atualize os repositórios e o `engine.ref` da org na ordem de
sempre. O que muda:

| O que muda | O que fazer |
|---|---|
| `hermes-rollback` com `target` **vazio** volta só os targets da **última promoção** (antes, todos) | Avise quem faz rollback: para todos, use `*`. Veja [Fazer rollback](../guias/rollback.md) |
| O smoke e o rollback automático cuidam só do que a promoção mudou | Nada. Na primeira promoção depois de atualizar, o que ainda espera o próximo ambiente é testado uma vez |
| Os PRs do Hermes têm **um commit só** | Nada. Mesma permissão do App ou do PAT |
| `.github` privado passa a funcionar com o App Hermes Leitura | Só se o seu é privado: configure o App e copie a linha `HERMES_LEITURA_CHAVE` para o `hermes-promover.yml` e o `hermes-rollback.yml`. Veja [`.github` privado](../guias/configurar-apps.md#github-privado) |
| `HERMES_SEM_ORG` não vale onde o App Leitura está configurado. Com PAT e `.github` invisível, ela precisa ser variable **da org** | Só para quem usa o Hermes sem org de propósito |
| Reexecutar (**Re-run**) um run antigo de PR recusa se a base mudou | Atualize a branch do PR, ou feche e reabra |
| `hermes.yml` (caller de CI) | Nenhuma linha nova: só a versão |

Para voltar à v0.33.0, reverta o PR da atualização inteiro, como sempre. Não há campo novo na org.

### Subindo para a v0.33.0

```mermaid
flowchart LR
    P["1. Portal"] --> C["2. Imagens de produção"]
    C --> Q["3. Aprovadores"]
    Q --> R["4. Repositórios e engine.ref"]
    R --> K["5. Chaves novas na org"]
```

**1. O portal primeiro.** O relatório ganhou campos (`resumed`, `content_hash`) e o portal antigo ignora
relatórios que não conhece. A versão nova do portal também exige login e confere quem entra: leia
[Para quem publica o portal](../guias/ler-portal.md#para-quem-publica-o-portal) antes.

**2. Confira cada overlay de produção** antes de atualizar o repositório:

```bash
kustomize build infra/kubernetes/kustomize/<alvo>/overlays/prod | grep image:
```

Imagem pública, por tag ou fora do `registry` da org (sidecar, init, job) passa a reprovar com `CFG011`
**no próximo PR que mude o render daquele overlay**, inclusive a próxima promoção. O que já roda
continua rodando. Troque por uma imagem da org por digest ou faça dela um target. Base remota e chart
Helm inflado pelo Kustomize também não passam (`CFG015`).

**3. Confira quem aprova.** Fora do modo dev, os
[quatro olhos](../guias/aprovar-producao.md#quatro-olhos-quem-conta) valem já na atualização, no modo
`estrito`: não conta quem pediu, quem empurrou commit no PR nem quem escreveu o código. Se todos do time
escrevem código, ponha um aprovador de fora na lista **antes**. O modo `cruzado` só pode entrar depois
(passo 5).

**4. Atualize os repositórios** e depois o `engine.ref` da org, na ordem de sempre. O que muda neles:

| O que muda | O que fazer |
|---|---|
| Cada target com imagem é **reconstruído uma vez** (`CAC001`, só informação), com a mesma versão SemVer | Esperado: as imagens antigas não têm a prova nova. O PR que atualiza o engine seleciona todos. Se o build não é reprodutível, o digest muda e sobe pela cadeia como qualquer build: atualize junto de uma entrega |
| Mudar a `base/`, um patch ou componente que chega à produção pede aprovador (`PRD001`) | Avise o time |
| Afrouxar o ciclo ou ligar/renovar o modo dev pede um aprovador da org (`GOV010`) | Confira `aprovadores_padrao`: pessoas, ou time com o [App Leitura](../guias/configurar-apps.md) |
| O modo dev do repositório tem total de 180 dias, contado do histórico | Quem já passou perde o modo (`DEV005`). Só a org estende |
| Digest tirado por rollback fica em quarentena | Vale também para rollbacks antigos cujo digest não voltou: rode `hermes quarentena`. Veja [Liberar um digest](../guias/liberar-quarentena.md) |
| Push que falhou é retomado pelo próximo | Um target com teste quebrado na `main` reprova os pushes seguintes até ser corrigido |
| `hermes-rollback` com `target` e `digest` | Opcional: copie o caller do `hermes init`. O antigo continua funcionando |
| `hermes.yml` (caller) | Nenhuma linha nova: só a versão |

**5. Chaves novas na org por último.** Só publique `governanca.quatro_olhos` e
`governanca.modo_dev_total_dias` depois que **todos** os repositórios estiverem na v0.33.0.

### Subindo para a v0.32.0

| O que muda | O que fazer |
|---|---|
| O caller precisa de `pull-requests: write` | Sem ela o GitHub **recusa iniciar** o workflow |
| O `hermes-org.yml` precisa ser lido | Deixe o `.github` legível **antes** |
| `.semgrepignore`, `nosemgrep`, `.trivyignore`, `.gitleaks*` não dispensam mais | Faça o merge dos waivers **antes** |
| O cache por conteúdo muda para quem tem `global.json`, `Directory.*`, `nuget.config` ou lock na raiz | As imagens são reconstruídas uma vez |
| Aprovador por time | Configure o App Hermes Leitura, ou liste logins |
| Apps no lugar do PAT | Opcional. Veja [Criar os GitHub Apps](../guias/configurar-apps.md) |

## Saída em anéis (`hermes bump`)

Desde a v0.42.0. Em vez de abrir à mão o PR de cada repositório, a plataforma deixa um robô
abrir, **um anel de cada vez**
([ADR 0036](../explicacao/adrs.md)).
O PR se chama `chore(hermes): engine hermes/vA → hermes/vB`, roda o CI do repositório com a
versão nova e só troca as linhas da versão. Para voltar atrás, o time reverte o PR.

```mermaid
timeline
    title Uma versão nova do engine chegando aos repositórios (padrão)
    Dia da Release : anel 0 (sandboxes)
    + 3 dias úteis : anel 1 (times voluntários)
    + 5 dias úteis depois do anel 1 : anel 2 (todos os outros)
```

Os anéis ficam no bloco [`hermes`](../referencia/hermes-org-yml.md#hermes-saida-em-aneis) do
`hermes-org.yml`:

```yaml
hermes:
  aneis:
    0: [sandbox-a, sandbox-b]   # recebem no dia da Release
    1: [loja-web]               # times voluntários
  anel_padrao: 2                # quem não foi listado
```

- **Ver o plano sem abrir nada:** `hermes bump --org acme --dry-run`.
- **Segurar a saída** (um anel deu problema): `hermes.segurar: true`, ou uma issue aberta com a
  etiqueta `hermes-segurar-anel` no `.github` ou no engine. Feche a issue quando sair a correção.
- **Voltar atrás em lote:** `hermes bump --org acme --reverter hermes/vX.Y.Z` abre o PR de volta
  em cada repositório que mergeou aquele bump.
- **Rodar todo dia:** um workflow agendado no `.github` da org. O modelo está na
  [referência do CLI](../referencia/cli.md#hermes-bump-saida-em-aneis).

Os passos manuais acima continuam valendo para quem não usa o `hermes bump`.

## Passo a passo: voltar

1. **Um repositório:** reverta o PR da atualização **inteiro** (`gh pr revert <número>`, ou o botão
   **Revert**). Não troque só o número: um workflow antigo não conhece os secrets que o caller novo
   repassa, e o GitHub recusa iniciá-lo. Se o `hermes.yml` ganhou campos novos depois, tire-os no
   mesmo PR.
2. **A org:** se o `hermes-org.yml` já usa campos novos, **tire-os primeiro** e faça o merge. Depois
   volte o `engine.ref` e, por fim, os repositórios.
3. Voltando para antes da v0.33.0: tire `quatro_olhos` e `modo_dev_total_dias` do `hermes-org.yml`
   primeiro. A quarentena, os quatro olhos e a conferência do render deixam de ser cobrados.
4. Voltando para antes da v0.35.0: tire `implantacao` do `hermes-org.yml` e dos `hermes.yml` primeiro.
   Sem o engine novo, ninguém espera o CD: o smoke por URL volta a poder medir a versão anterior.
5. Com `permitir_pat: false` publicado, versões anteriores à v0.32.0 não leem o arquivo e não sabem
   usar o App: volte o campo e garanta o PAT de reserva antes.

As imagens já publicadas continuam valendo: a assinatura aceita qualquer tag de versão do engine.

### Como uma versão do engine é lançada

Uma versão nova é validada **no uso real**, não por um teste à parte. Quem mantém o engine faz o
merge do PR da versão, cria a tag `hermes/vX.Y.Z` e a Release sai na hora, com o texto do
`CHANGELOG.md`. Depois, a versão passa pelos anéis: primeiro os repositórios **sandbox do anel 0**,
onde a plataforma roda um ciclo completo (PR, entrega até produção, migração de banco e rollback).
Só depois disso ela chega aos outros anéis. Um defeito da entrega aparece no anel 0, e a espera
entre os anéis segura o impacto nos times.

O E2E hermético do engine (o CLI de verdade com Dagger, registry, git e cosign, sem tocar na org)
continua existindo, mas **não roda mais sozinho**, nem antes da tag: demorava cerca de 40 minutos
por versão e atrasava as correções
([ADR 0036](../explicacao/adrs.md), adendo de 09/12/2026). Agora ele só roda por disparo
manual, para investigar um defeito. Detalhes:
[E2E do engine]({hermes_github}/hermes-engine/blob/main/docs/referencia/e2e.md).

### A versão do engine é que está ruim

As tags `hermes/v*` não mudam de lugar (ruleset `hermes-tags`). A correção sai **sempre** numa versão
nova. Enquanto isso, volte os repositórios. Se a suspeita é de versão **comprometida**, e não só com
defeito:

1. volte os repositórios e congele `prod` (`ciclo.entrega.pausar`);
2. liste o que foi construído com ela: `engine.ref` no `hermes-report.json` de cada execução;
3. reconstrua a partir da versão boa. A assinatura antiga **continua válida**, então não confie só
   nela;
4. trate as credenciais que aqueles jobs alcançavam como [vazadas](segredo-vazado.md).

## Como saber que deu certo

- `hermes doctor` verde, com `usa o engine hermes/vX.Y.Z`.
- O `Hermes CI` do PR ficou verde e o rodapé do comentário mostra a versão.
- Depois do merge, a entrega abriu o PR de promoção (ou disse "nada a promover").

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| **Startup failure** | Falta uma permissão, ou o caller repassa um secret que a versão não conhece | Compare com o [caller de referência](../referencia/workflows.md) |
| `caller usa X e hermes.yml diz Y; alinhe` | Versões diferentes | Iguale os três valores |
| `engine-ref ... difere da versão do workflow chamado` | `uses:` e `engine-ref` diferentes | Iguale |
| `CFG001` com campo desconhecido, em vários repositórios ao mesmo tempo | O `hermes-org.yml` ganhou um campo novo cedo demais | Tire o campo num PR no `.github` |
| Código 4, `O Hermes não avalia sem a configuração da org` | `.github` ilegível | Deixe-o legível |
| Todas as imagens reconstruíram (`CAC001`) | Imagens sem a prova da v0.33.0, ou mudança do hash de conteúdo | Normal, uma vez por target |
| `CAC001` de novo, em conteúdo novo | Alguém publicou a etiqueta `hash-` fora do Hermes | Confira quem escreve no registry |
| O portal não mostra as execuções novas | Portal mais antigo que o contrato | Atualize o portal |
