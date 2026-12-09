# Regras (IDs)

Todo achado do Hermes tem um ID (duas a quatro letras e três números, como `DB001` ou
`TBD003`), uma severidade, uma mensagem e um **como corrigir**. Cada regra tem a sua seção nesta
página, com o endereço `#<id em minúsculas>`: o comentário do Hermes no PR leva direto para
`regras/#tbd003`, por exemplo. Este catálogo espelha o
[catálogo canônico do engine](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/referencia/regras.md).

- **Severidade:** `block` bloqueia (respeitando o modo do gate), `warn` avisa, `info` informa.
  `block/warn` depende do modo (`seguranca.modo`).
- **Dispensável:** se um waiver pode cobrir o achado.

## Configuração

### `CFG001` · Contrato inválido {#cfg001}

**Severidade:** block · **Dispensável:** não

Contrato inválido (campo, tipo, chave desconhecida).

**O que fazer:** rode `hermes validate` na raiz do repositório: a mensagem diz o campo e a linha. Corrija o `hermes.yml` (ou o arquivo apontado) conforme a [referência do hermes.yml](hermes-yml.md).

### `CFG002` · Falta o hermes.yml {#cfg002}

**Severidade:** block · **Dispensável:** não

`hermes.yml` ausente.

**O que fazer:** crie o `hermes.yml` na raiz com `hermes init` ou siga [Adotar um repositório](../guias/adotar-repositorio.md).

### `CFG010` · Overlay não renderiza {#cfg010}

**Severidade:** block · **Dispensável:** não

Overlay alterado (ou, desde a v0.33.0, de produção cujo render muda) não renderiza (`kustomize build`) ou falha no `kubeconform -strict`.

**O que fazer:** rode `kustomize build` na pasta do overlay apontado, corrija o YAML até renderizar e confira o resultado com `kubeconform -strict`.

### `CFG011` · Imagem sem digest {#cfg011}

**Severidade:** block · **Dispensável:** não

Imagem de overlay sem `digest: sha256:...` ou com tag. Desde a v0.33.0, em produção: qualquer imagem de um **render** que muda (contêiner, init, volume, CronJob) sem digest, com tag ou fora do `registry` da org.

**O que fazer:** não escreva a imagem à mão no overlay: quem grava `digest: sha256:...` é o PR de promoção do Hermes. Tire a tag (ou a imagem de fora do `registry` da org) e deixe a promoção trazer o digest.

### `CFG012` · Target sem base do Kustomize {#cfg012}

**Severidade:** block · **Dispensável:** não

Target do plano com `Dockerfile` sem `infra/kubernetes/kustomize/<alvo>/base/kustomization.yaml`.

**O que fazer:** crie `infra/kubernetes/kustomize/<target>/base/kustomization.yaml` para o target com `Dockerfile`, como em [Adicionar um target](../guias/adicionar-target.md).

### `CFG013` · Canal do Teams para target que não existe {#cfg013}

**Severidade:** block · **Dispensável:** não

`notificacoes.teams.targets` no `hermes.yml` com uma chave que não é ID de target nem contexto (o começo do ID, antes de um `-`) do repositório. Veja [Avisos no Teams](../guias/teams.md) (desde a v0.30.0).

**O que fazer:** use em `notificacoes.teams.targets` só IDs de target ou de contexto que existem no repositório (veja [Avisos no Teams](../guias/teams.md)), ou apague a chave que sobrou.

### `CFG014` · Smoke sem nada para testar {#cfg014}

**Severidade:** warn · **Dispensável:** —

Ambiente com `smoke: true` e nenhum target com check em `alvos.smoke`: o smoke passa sem testar nada (desde a v0.32.0).

**O que fazer:** acrescente um check em [`alvos.smoke`](hermes-yml.md#alvossmokeid) para pelo menos um target, ou desligue o `smoke` desse ambiente.

### `CFG015` · Overlay que não dá para conferir {#cfg015}

**Severidade:** block · **Dispensável:** não

Overlay que não dá para conferir. Em qualquer ambiente: mais de um `kustomization` na pasta, ou com outro nome que não `kustomization.yaml`. Em produção, também: campo fora da lista aceita, referência remota ou fora do repositório, link simbólico ou submódulo (desde a v0.33.0).

**O que fazer:** deixe um só `kustomization.yaml` por pasta e, em produção, tire do overlay referências remotas, links simbólicos e campos fora da lista aceita.

## Política e governança

### `POL001` · Segurança abaixo do piso da org {#pol001}

**Severidade:** block · **Dispensável:** não

`seguranca` abaixo do piso da org.

**O que fazer:** suba `seguranca.nivel` e `seguranca.modo` no `hermes.yml` até, pelo menos, o piso que a mensagem mostra (ele vem do `hermes-org.yml`).

### `CMT001` · Título do PR fora do padrão {#cmt001}

**Severidade:** block · **Dispensável:** não

Título do PR fora de Conventional Commits (desde a v0.21.0). O título vira o assunto do commit do squash e a versão; o corpo do PR vira o corpo do commit (desde a v0.23.0). PRs do próprio Hermes (branch `hermes/`) ficam de fora. Veja [o formato do título](#cmt001-o-titulo-do-pr).

**O que fazer:** edite o título do PR para o formato `<tipo>(<escopo>): <descrição>` (por exemplo `fix(loja-api): corrige o total`); o Hermes CI roda de novo sozinho. Veja [o formato do título](#cmt001-o-titulo-do-pr).

### `GOV001` · Adoção: vale o hermes.yml do PR {#gov001}

**Severidade:** info · **Dispensável:** —

Adoção: a base não tem `hermes.yml`, então vale o do head.

**O que fazer:** nada: é o PR de adoção. Depois do merge, vale o `hermes.yml` da `main`.

### `GOV002` · Repositório fora da governança {#gov002}

**Severidade:** warn · **Dispensável:** —

O `hermes ci` rodou num repositório fora de `governanca.repositorios` do `hermes-org.yml`: sem ruleset, o `Hermes CI` não é obrigatório. Peça ao time da plataforma para incluir o repositório. Nunca bloqueia.

**O que fazer:** peça ao time da plataforma para incluir o repositório em `governanca.repositorios` do `hermes-org.yml`.

### `GOV008` · Waiver junto com outras mudanças {#gov008}

**Severidade:** block · **Dispensável:** não

O PR adiciona waiver junto com outras mudanças.

**O que fazer:** tire o waiver deste PR e abra um PR só com a mudança em `.hermes/waivers.yml`, como em [Pedir um waiver](../guias/waivers.md#passo-a-passo).

### `GOV009` · O PR afrouxa a segurança {#gov009}

**Severidade:** block · **Dispensável:** não

O PR afrouxa `seguranca` em relação à base.

**O que fazer:** não afrouxe `seguranca` num PR comum: volte o valor da base. Se precisa mesmo baixar, fale com o time da plataforma.

### `GOV010` · O PR afrouxa o ciclo sem aprovação da org {#gov010}

**Severidade:** block · **Dispensável:** não

O PR afrouxa o `ciclo` do `hermes.yml`, o bloco `trunk` (desde a v0.41.0) ou liga/renova o `modo_dev` sem a aprovação, no próprio PR, de alguém de `aprovadores_padrao` da org que não seja o autor nem tenha empurrado commit. Só o modo dev da **org** aceita a etiqueta aqui (desde a v0.33.0). Veja [o que é afrouxar](../explicacao/governanca-da-base.md#afrouxar-o-ciclo-pede-a-org).

**O que fazer:** peça a aprovação de alguém de `aprovadores_padrao` da org no próprio PR (qualquer aprovador, exceto quem abriu o PR ou empurrou commit nele), ou desfaça a mudança no `ciclo`, no `trunk` ou no `modo_dev`.

### `WAI001` · Waiver expirado {#wai001}

**Severidade:** warn · **Dispensável:** não

Waiver expirado.

**O que fazer:** corrija o problema que o waiver dispensava e apague o waiver vencido, ou renove-o num PR próprio, como em [Quando o waiver vence](../guias/waivers.md#quando-o-waiver-vence).

### `WAI002` · Waiver longo demais {#wai002}

**Severidade:** block · **Dispensável:** não

Validade do waiver acima de `waivers.max_dias` da org.

**O que fazer:** encurte a validade do waiver para o máximo da org (`waivers.max_dias`) e renove depois, se ainda precisar.

### `WAI003` · Waiver para regra que não aceita waiver {#wai003}

**Severidade:** block · **Dispensável:** não

Waiver para regra que nunca pode ser dispensada.

**O que fazer:** apague o waiver: esta regra não aceita waiver, então a correção é no código ou na configuração. Veja [o que pode e o que não pode](../guias/waivers.md#o-que-pode-e-o-que-nao-pode).

### `WAI004` · Waiver com data no futuro {#wai004}

**Severidade:** block · **Dispensável:** não

Waiver com `criado` no futuro (data UTC; desde a v0.32.0).

**O que fazer:** corrija a data `criado` do waiver para hoje ou antes (data UTC).

### `APR001` · Aprovador é um time e o CI não lê os membros {#apr001}

**Severidade:** warn · **Dispensável:** —

Há uma aprovação pendente e o aprovador é um **time**, mas o CI não tem como ler os membros dele. Configure o [App Hermes Leitura](../guias/configurar-apps.md) ou liste os usuários (desde a v0.32.0).

**O que fazer:** peça à plataforma para configurar o [App Hermes Leitura](../guias/configurar-apps.md) ou troque o time da lista de aprovadores pelos logins das pessoas.

## Trunk-based

Desde a v0.41.0 ([ADR 0035](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0035-garantias-trunk-based.md)).
Rodam no job Política, só no evento `pull_request` (não na fila de merge). Começam em `warn`; a
org liga `block` no bloco [`trunk`](hermes-org-yml.md#trunk). Só em PR para a branch padrão: um PR
empilhado sobre outra branch é avaliado quando chega à `main`, e os PRs para `release/*` ficam
de fora. Os PRs do Hermes (`hermes/*`) também. O que fazer em cada uma está em
[Entendendo o vermelho do Hermes](../guias/entender-o-vermelho.md#avisos-trunk-based-tbd001-tbd002-e-tbd003).

### `TBD001` · Branch de vida longa {#tbd001}

**Severidade:** warn/block · **Dispensável:** sim (`branch-longa`)

Branch de vida longa: o commit mais antigo do PR (data de autoria; rebase não zera) tem mais dias que `trunk.branch_idade_max_dias` (padrão 3). PR `hotfix/*` fica de fora.

**O que fazer:** quebre o trabalho em PRs menores que entram na `main` em poucos dias, protegendo o que não está pronto com [feature flag](../guias/feature-flags.md). Veja [os avisos trunk-based](../guias/entender-o-vermelho.md#avisos-trunk-based-tbd001-tbd002-e-tbd003).

### `TBD002` · PR grande {#tbd002}

**Severidade:** warn/block · **Dispensável:** sim (`pr-grande`)

PR grande: linhas acrescentadas + removidas desde o ancestral comum, sem binários e sem `trunk.ignorar` (padrão: `**/*.lock`, `**/package-lock.json`, `**/pnpm-lock.yaml`, `**/packages.lock.json` (NuGet), `**/go.sum` e `**/generated/**`; a lista do repositório **substitui** a padrão), acima de `trunk.pr_linhas_max` (padrão 400).

**O que fazer:** divida o PR em partes menores, cada uma com o Hermes CI verde. Veja [os avisos trunk-based](../guias/entender-o-vermelho.md#avisos-trunk-based-tbd001-tbd002-e-tbd003).

### `TBD003` · main vermelha {#tbd003}

**Severidade:** warn/block · **Dispensável:** sim (`main-vermelha`)

`main` vermelha: o último `Hermes CI` decidido nos 10 commits mais recentes da `main` falhou, e o título do PR não é `fix` nem `revert`. Diz desde qual commit e o `git revert` que destrava. O job Política lê os status com `statuses: read` (repositório público ou privado); se a leitura falhar, não avalia. Severidade de `trunk.main_vermelha`.

`warn/block` segue `trunk.modo` (`TBD001`, `TBD002`) e `trunk.main_vermelha` (`TBD003`); com
`desligado`, a regra não roda.

**O que fazer:** primeiro destrave a `main`: abra um PR `fix` com a correção ou `revert` do commit que a quebrou, como em [A main está vermelha](../guias/entender-o-vermelho.md#a-main-esta-vermelha-corrija-ou-desfaca).

## Banco de dados

Desde a v0.42.0 ([ADR 0037](../explicacao/adrs.md)).
Valem para targets com migrações do Liquibase na pasta `infra/database/liquibase/<target>/`.
`DB001` a `DB005` rodam no job Política, só no PR para a branch padrão: o Hermes compara essa
pasta entre o ancestral comum e o seu PR. `DB006` aparece em qualquer evento; `DB007`, quando o
render de um overlay de produção muda. Começam em `warn` (avisam, não reprovam); a org (ou o
`hermes.yml`) liga `block` ou `desligado` no campo [`banco.regras`](hermes-yml.md#banco).
Afrouxar `banco.regras` num PR pede um aprovador da org (`GOV010`). Como as migrações rodam, em
linguagem simples, está em [Migrações de banco](../guias/migracoes-de-banco.md).

### `DB001` · changeSet já aplicado foi alterado {#db001}

**Severidade:** warn/block · **Dispensável:** sim (`changeset-alterado`)

Um changeSet (`id` + `author` + arquivo) que já existia antes do seu PR mudou o que o Liquibase
confere (o checksum). Mudar `comment`, `preConditions`, `rollback`, `validCheckSum`, `modifySql`
ou espaços não conta. Também vale para o arquivo de um `sqlFile` que um changeSet antigo usa.
Ficam de fora os changeSets com `runOnChange="true"` ou `validCheckSum`.

**O que fazer:** não edite o que já rodou em algum banco: o Liquibase recusa o changeSet alterado
e a implantação para. Volte o changeSet antigo como estava e escreva um **changeSet novo** com a
correção.

### `DB002` · changeSet novo sem rollback {#db002}

**Severidade:** warn/block · **Dispensável:** sim (`sem-rollback`)

changeSet novo sem rollback escrito (`<rollback>`, `rollback:` ou `--rollback`; um rollback vazio
vale) com uma mudança que o Liquibase não sabe desfazer sozinho. Ele desfaz sozinho: `addColumn`,
`addDefaultValue`, `addForeignKeyConstraint`, `addLookupTable`, `addNotNullConstraint`,
`addPrimaryKey`, `addUniqueConstraint`, `createIndex`, `createSequence`, `createTable`,
`createView`, `dropNotNullConstraint`, `renameColumn`, `renameSequence`, `renameTable`,
`renameView`, `tagDatabase`, `empty` e `output`. Qualquer outra mudança (`sql`, `sqlFile`,
`dropTable`, `update`, `delete`, `loadData`...) precisa de rollback escrito.

**O que fazer:** escreva o rollback do changeSet (o SQL que desfaz a mudança). Se não há como
desfazer (apagar dados, por exemplo), escreva um rollback vazio de propósito e diga isso no PR.

### `DB003` · Mudança destrutiva antes da hora {#db003}

**Severidade:** warn/block · **Dispensável:** sim (`destrutivo`)

changeSet novo ou alterado que apaga ou troca algo (`dropTable`, `dropColumn`, `modifyDataType`,
ou SQL com `DROP`/`TRUNCATE`) fora do label `pos`. A migração roda **antes** da aplicação nova
subir, e a aplicação antiga, ainda no ar, continua lendo o que ele apaga. Pede a aprovação do
time de banco (CODEOWNERS em `infra/database/`).

**O que fazer:** expandir e contrair. Nesta versão, só acrescente (a coluna nova, por exemplo).
Apague o que sobrou numa versão **seguinte**, com `labels="pos"`: esse changeSet roda depois que
a aplicação nova está no ar.

### `DB004` · Arquivo de fora da pasta do target {#db004}

**Severidade:** warn/block · **Dispensável:** sim (`fora-da-pasta`)

Changelog de `infra/database/liquibase/<target>/` com `include`, `includeAll` ou `sqlFile` que
aponta para fora da pasta do target. A imagem de migração leva só a pasta dele, e num banco
compartilhado cada target é dono dos seus objetos.

**O que fazer:** traga o arquivo para dentro da pasta do target (ou copie o que ele precisa).

### `DB005` · Changelog ilegível {#db005}

**Severidade:** warn/block · **Dispensável:** não

Um arquivo `.xml`, `.yaml`/`.yml`, `.json` ou `.sql` formatado em `infra/database/liquibase/`
que se diz changelog e não pôde ser lido (XML inválido ou com `DOCTYPE`/`ENTITY`, YAML
inválido). XML que não é `databaseChangeLog` e SQL sem `--liquibase formatted sql` não são
changelog e ficam de fora.

**O que fazer:** abra o arquivo no editor, corrija a sintaxe e rode `liquibase validate` na raiz
do repositório.

### `DB006` · Falta a imagem base das migrações {#db006}

**Severidade:** warn · **Dispensável:** —

Target implantável com a pasta `infra/database/liquibase/<target>/` e `banco.modo` diferente de
`desligado`, mas sem `banco.imagem_base` (no `hermes-org.yml` ou no `hermes.yml`). A imagem de
migração `<registry>/<target>-banco` não é construída e a promoção leva só a aplicação. Aparece em
qualquer evento, no job Política.

**O que fazer:** peça à plataforma o `banco.imagem_base` da org (por exemplo
`ghcr.io/acme/hermes-liquibase:0.43.1`), ou defina no `hermes.yml`. Se o target não deve rodar
migração, use `banco.modo: desligado`.

### `DB007` · Migração sem marcador {#db007}

**Severidade:** warn · **Dispensável:** —

O overlay de produção cujo render mudou tem os Jobs do componente `liquibase` (label
`hermes/banco`), mas não tem o **marcador** `<target>-banco-versao`: um `PodTemplate` inerte com o
label `hermes/banco: versao`. É uma cópia antiga do componente, de antes da v0.43.0.

Por que importa: os Jobs de migração são hooks do Argo CD, e o Argo CD não olha os hooks para
decidir se algo mudou. Sem o marcador, uma promoção que só troca o digest de `<target>-banco` (a
aplicação igual, como num revert que reaproveita a imagem do cache) ou o PR que inclui o
componente num overlay deixam a Application `Synced`, e a migração **não roda**. O marcador leva o
mesmo digest dos Jobs: digest novo deixa a Application `OutOfSync`, e a sincronização roda a
migração sem reiniciar a aplicação.

**O que fazer:** copie de novo a pasta `components/liquibase/` do engine (na versão do seu
`engine.ref`) para `infra/kubernetes/components/liquibase/` do seu repositório. A cópia nova tem o
arquivo `versao.yaml`. Enquanto a cópia não chega, depois de uma promoção que só troca a migração,
sincronize a Application à mão no Argo CD. Veja
[Migrações de banco](../guias/migracoes-de-banco.md#o-marcador-da-migracao).

## Entrega e produção

### `ACE001` · Candidata sem aceite {#ace001}

**Severidade:** block · **Dispensável:** não

PR da candidata sem aceite (UAT) de quem pode aceitar. Não contam o autor nem, desde a v0.33.0, quem participou da entrega ([quatro olhos](../guias/aprovar-producao.md#quatro-olhos-quem-conta)). Desde a v0.26.0, a lista `aceite` vem do `hermes.yml` da base.

**O que fazer:** peça o aceite a alguém da lista `aceite` (qualquer aprovador, exceto quem abriu o PR ou participou da entrega), como em [Aceitar a candidata](../guias/aprovar-producao.md#parte-1-aceitar-a-candidata-uat).

### `REL001` · Arquivo de entrega já liberado foi alterado {#rel001}

**Severidade:** block · **Dispensável:** não

O PR altera ou remove arquivo já liberado em `infra/releases/`.

**O que fazer:** não mexa em arquivo já liberado de `infra/releases/`: volte o arquivo como estava. Uma mudança nova vai numa candidata nova.

### `REL002` · Produção sem candidata aceita {#rel002}

**Severidade:** block · **Dispensável:** não

Digest novo em overlay de produção, ou imagem nova no render dela (desde a v0.33.0), fora de uma candidata aceita (ou do registro de um PR urgente de hotfix válido).

**O que fazer:** leve a produção pelo caminho até produção: candidata (rc), aceite e PR de produção do Hermes. Veja [Candidata e aceite](../explicacao/candidata-e-aceite.md).

### `REL003` · Versão já liberada com outro conteúdo {#rel003}

**Severidade:** warn · **Dispensável:** —

A candidata (ou o PR de produção) leva um target cuja versão **já foi liberada com outro conteúdo**: a tag `<alvo>/vX.Y.Z` (ou `vX.Y.Z`, target na raiz) já existe em outro commit. Na liberação, o target recebe a **próxima versão livre** (pelo menos PATCH acima da maior liberada), com tag e Release próprios. Imagem reconstruída do **mesmo conteúdo** não gera aviso: vai sem tag nem Release novos, e o PR diz isso numa linha. O aviso aparece no corpo do PR e no `Hermes CI`; nunca bloqueia. Veja [o que fazer](../guias/diagnosticar-hermes-ci.md#rel003-a-versao-ja-foi-liberada) (desde a v0.36.0; com este comportamento desde a v0.40.0).

**O que fazer:** em geral, nada: o target sai na próxima versão livre. Se a versão precisa ser outra, veja [o que fazer](../guias/diagnosticar-hermes-ci.md#rel003-a-versao-ja-foi-liberada).

### `PRD001` · Produção sem aprovação {#prd001}

**Severidade:** block · **Dispensável:** não

PR que muda produção (o overlay ou, desde a v0.33.0, o **render** dele) sem APPROVED de aprovador permitido no último commit. Não contam o autor nem quem pediu (a promoção ou o rollback), empurrou commit no PR ou escreveu o código entregue ([quatro olhos](../guias/aprovar-producao.md#quatro-olhos-quem-conta)); a mensagem diz quem não contou e por quê. Comentar depois de aprovar não anula a aprovação; pedir mudança ou descartar a revisão anula. Desde a v0.26.0, a lista de aprovadores vem do `hermes.yml` da base.

**O que fazer:** peça a aprovação a alguém da lista de aprovadores de produção (qualquer aprovador, exceto quem abriu o PR, pediu a promoção ou escreveu o código entregue). Veja [Aprovar uma produção](../guias/aprovar-producao.md#parte-2-aprovar-a-producao).

### `ENV001` · Ambiente congelado {#env001}

**Severidade:** block · **Dispensável:** não

O PR altera o overlay (`infra/kubernetes/kustomize/<alvo>/overlays/<env>/`) ou o render dele (desde a v0.33.0), a candidata ou o aceite de um ambiente que está em `ciclo.entrega.pausar` no `hermes.yml` da branch base (desde a v0.23.0). Descongele num PR próprio antes. O PR de rollback do Hermes (título `hermes: rollback` e branch `hermes/rollback-`) passa se só devolve overlays a digests que o ambiente já usou. Veja [como o Hermes descobre o ambiente](#env001-ambiente-congelado).

**O que fazer:** espere o descongelamento ou, se for a hora, tire o ambiente de `ciclo.entrega.pausar` num PR só com essa mudança e atualize a branch do PR bloqueado. Veja [como o Hermes descobre o ambiente](#env001-ambiente-congelado).

### `DPL001` · Implantação não confirmada {#dpl001}

**Severidade:** block · **Dispensável:** não

Com [`implantacao.confirmar`](hermes-yml.md#cicloimplantacao) ligado: a promoção (ou o rollback) não foi confirmada no ambiente. O CD postou `failure`/`error` no GitHub Deployment do commit (ou de um descendente na `main`), nenhum `success` chegou em `prazo_minutos` contados do merge, ou o job não lê os Deployments (`deployments: read`). Nada segue: sem smoke, próximo passo, tag nem Release, e **sem rollback automático**. A execução falha e o push seguinte reavalia (desde a v0.35.0).

**O que fazer:** veja no Argo CD por que a implantação não ficou saudável, corrija e faça um novo push. Detalhes em [DPL001](../guias/diagnosticar-hermes-ci.md#dpl001-a-implantacao-nao-foi-confirmada).

## Quarentena

Desde a v0.33.0. Um digest que um [rollback](../guias/rollback.md) tira de um ambiente fica em
quarentena ali. Tudo é conferido contra a `main` de agora. Passo a passo em
[Liberar um digest em quarentena](../guias/liberar-quarentena.md).

### `QUA001` · Digest em quarentena {#qua001}

**Severidade:** block · **Dispensável:** não

O PR leva a um ambiente (ou a uma candidata) um digest que um rollback tirou dele ou do ambiente anterior, ou uma imagem do mesmo conteúdo.

**O que fazer:** corrija o defeito que causou o rollback e promova uma imagem nova. Se a mesma imagem precisa mesmo voltar, siga [Liberar um digest em quarentena](../guias/liberar-quarentena.md).

### `QUA002` · Liberação de quarentena inválida {#qua002}

**Severidade:** block · **Dispensável:** não

Liberação em `.hermes/quarentena/` inválida, que não corresponde a uma rejeição em vigor, junto com outra mudança, ou que muda ou apaga uma que já existe.

**O que fazer:** deixe no PR só o arquivo novo da liberação, apontando para uma rejeição em vigor, como em [Liberar um digest em quarentena](../guias/liberar-quarentena.md#passo-a-passo).

### `QUA003` · Liberação de quarentena sem aprovação {#qua003}

**Severidade:** block · **Dispensável:** não

Liberação sem APPROVED de um aprovador de produção (sem lista, qualquer revisor) que não seja o autor nem tenha empurrado commit no PR.

**O que fazer:** peça a aprovação de um aprovador de produção (qualquer aprovador, exceto quem abriu o PR ou empurrou commit nele).

## Gates

### `INF001` · A infraestrutura falhou {#inf001}

**Gate:** vários · **Severidade:** block/warn · **Dispensável:** não

A **infraestrutura** falhou (Dagger, registry, API do GitHub, download do scanner) e algo não pôde ser avaliado. Código de saída 4, gate `error`. Não é erro do seu código: reexecute o job (desde a v0.32.0).

**O que fazer:** não é o seu código: abra a execução e use *Re-run failed jobs*. Se continuar, veja [GitHub ou registry fora](../operacao/github-ou-registry-fora.md).

### `TST001` · Build ou testes falharam {#tst001}

**Gate:** `test` · **Severidade:** block/warn · **Dispensável:** sim

Build ou testes de um target falharam.

**O que fazer:** abra o job de testes, ache o teste que falhou e rode o mesmo comando no seu computador (`hermes ci --execute`) até passar. Veja [Diagnosticar o Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md#passo-a-passo).

### `BLD001` · O build da imagem falhou {#bld001}

**Gate:** `build` · **Severidade:** block/warn · **Dispensável:** não

Em PR, fila de merge ou dispatch, o build da imagem de um target afetado (sem publicar) falhou. A mensagem traz o fim do erro e o comando para reproduzir na raiz do repo: `docker build -f <target>/Dockerfile .` (desde a v0.26.0). Nenhum waiver dispensa: imagem quebrada não pode ser implantada. Ao publicar na `main`, bloqueia sempre. Registry ou rede fora do ar é `INF001`, não `BLD001` (desde a v0.32.0).

**O que fazer:** rode o comando da mensagem (`docker build -f <target>/Dockerfile .`) na raiz do repositório e corrija o `Dockerfile`. Veja [BLD001](../guias/diagnosticar-hermes-ci.md#bld001-o-build-da-imagem-falhou).

### `CAC001` · Imagem reconstruída por falta de prova {#cac001}

**Severidade:** info · **Dispensável:** —

Havia imagem publicada para o mesmo conteúdo, mas sem prova de que a `main` a construiu: foi reconstruída. Esperado uma vez por target ao subir para a v0.33.0. Veja [cache por conteúdo](../explicacao/cache-por-conteudo.md#a-prova).

**O que fazer:** nada: o Hermes reconstruiu a imagem e da próxima vez reaproveita.

### `SEC001` · Segredo no código {#sec001}

**Gate:** `secrets` · **Severidade:** block · **Dispensável:** não

gitleaks encontrou segredo, inclusive em pasta de build versionada. `.gitleaks.toml`, `.gitleaksignore` e `gitleaks:allow` do repositório não dispensam (desde a v0.32.0).

**O que fazer:** revogue o segredo onde ele foi criado, tire-o do código e guarde-o num cofre ou secret. Veja [Segredo vazado](../operacao/segredo-vazado.md#segredo-no-codigo-sec001).

### `SAS001` · Achado de SAST {#sas001}

**Gate:** `sast` · **Severidade:** block/warn · **Dispensável:** sim

Semgrep encontrou achado. `.semgrepignore` e `nosemgrep` do repositório não dispensam: use waiver (desde a v0.32.0).

**O que fazer:** corrija o código apontado pelo Semgrep; se for falso positivo, peça um [waiver](../guias/waivers.md).

### `VUL001` · Dependência com vulnerabilidade {#vul001}

**Gate:** `vulnerability` · **Severidade:** block/warn · **Dispensável:** sim

Trivy: dependência com CVE HIGH/CRITICAL corrigível. `.trivyignore` e `trivy.yaml` do repositório não dispensam (desde a v0.32.0). Com CRITICAL, não é dispensável.

**O que fazer:** suba a dependência para a versão corrigida que a mensagem indica; sem como subir agora (e sem CRITICAL), peça um [waiver](../guias/waivers.md).

### `SCA001` · Licença proibida {#sca001}

**Gate:** `sca` · **Severidade:** block/warn · **Dispensável:** sim

Trivy: licença proibida/restrita em dependência.

**O que fazer:** troque a dependência por outra com licença permitida; se ela for mesmo necessária, peça uma exceção ao time jurídico e um [waiver](../guias/waivers.md).

### `SBM001` · SBOM não gerado {#sbm001}

**Gate:** `sbom` · **Severidade:** block/warn · **Dispensável:** sim

Syft não gerou o SBOM.

**O que fazer:** rode o CI de novo (em geral é passageiro); se continuar, confira se a imagem foi construída.

### `SIG001` · Imagem não assinada {#sig001}

**Gate:** `signature` · **Severidade:** block/warn · **Dispensável:** não

cosign não assinou a imagem publicada (sem `id-token: write`, por exemplo); bloqueante: a imagem não é promovida. Desde a v0.33.0, também: imagem reaproveitada sem a assinatura da `main` com o hash de conteúdo (ela nunca é assinada de novo). Nenhum waiver dispensa.

**O que fazer:** confira se o caller dá `id-token: write` ao job de publicação e rode o CI de novo. Veja [Assinatura das imagens](../explicacao/assinatura.md).

### `SIG002` · Digest sem a assinatura do engine {#sig002}

**Gate:** `signature` · **Severidade:** block/warn · **Dispensável:** não

PR de overlay (ou que põe uma imagem no render da produção, desde a v0.33.0) com digest sem assinatura do workflow do engine para este repo. Desde a v0.32.0, a assinatura precisa ser de uma tag de versão do engine, num push da branch padrão (ou da linha de manutenção registrada para o digest). Nenhum waiver dispensa.

**O que fazer:** não escreva digest à mão: use só digests que o Hermes publicou na `main` e levou por um PR de promoção. Veja [Assinatura das imagens](../explicacao/assinatura.md).

## Hotfix

Desde a v0.26.0. Valem para o PR da branch `hotfix/<nome>`, para o PR urgente que o Hermes abre
(`hermes: hotfix <N> para <prod>`) e para o registro `.hermes/hotfix/<N>.yml`. A política vem
sempre do `hermes.yml` da branch base. Passo a passo em
[Corrigir produção com hotfix](../guias/hotfix.md).

### `HOT001` · Hotfix desligado {#hot001}

**Severidade:** block · **Dispensável:** não

PR de branch `hotfix/` com o hotfix desligado na base: falta `ciclo.hotfix` ou `hotfix_pr` em `ciclo.canais`, ou o `hermes.yml` da base é inválido.

**O que fazer:** peça ao lead que ligue `ciclo.hotfix` e `hotfix_pr` em `ciclo.canais` num PR para a `main`, como em [Ligar o hotfix](../guias/hotfix.md#ligar-o-hotfix-no-hermesyml), ou abra um PR comum (sem `hotfix/`).

### `HOT002` · Autor não pode declarar hotfix {#hot002}

**Severidade:** block · **Dispensável:** não

O autor do PR `hotfix/` não está em `ciclo.hotfix.declarantes` (login ou time `<org>*<time>`).

**O que fazer:** peça a alguém de `ciclo.hotfix.declarantes` para abrir o PR `hotfix/`, ou abra um PR comum.

### `HOT003` · Hotfix sem chave do incidente {#hot003}

**Severidade:** block · **Dispensável:** não

Com `exigir_incidente`, o título do PR `hotfix/` não traz a chave do incidente (`[INC-123]`).

**O que fazer:** edite o título do PR e acrescente a chave do incidente, por exemplo `fix(loja-api): corrige o total [INC-123]`.

### `HOT004` · Hotfix que não é fix {#hot004}

**Severidade:** block · **Dispensável:** não

O título do PR `hotfix/` não é `fix` ou tem `!`. Hotfix só corrige (versão PATCH).

**O que fazer:** use um título `fix(...)` sem `!`: hotfix só corrige. Uma funcionalidade nova vai pelo caminho normal.

### `HOT005` · Pós-mortem vencido {#hot005}

**Severidade:** block/warn · **Dispensável:** não

Pós-mortem vencido: `posmortem_url` vazio depois de `posmortem_ate` num registro da base. Bloqueia PR `hotfix/` novo; nos outros PRs e no push é só aviso.

**O que fazer:** preencha o `posmortem_url` do registro em `.hermes/hotfix/<N>.yml` com o link do pós-mortem, num PR. Veja [O pós-mortem](../guias/hotfix.md#o-pos-mortem).

### `HOT006` · PR urgente sem aprovação {#hot006}

**Severidade:** block · **Dispensável:** não

PR urgente sem APPROVED de alguém em `ciclo.hotfix.aprovadores`. Não contam o autor do PR, o declarante nem, desde a v0.33.0, quem participou da entrega. No modo dev vale a etiqueta `hermes:aprovado`. Substitui o `PRD001` nesse PR.

**O que fazer:** peça a aprovação de alguém de `ciclo.hotfix.aprovadores` (qualquer aprovador, exceto quem abriu o PR, declarou o hotfix ou participou da entrega). Veja [Peça a aprovação](../guias/hotfix.md#5-peca-a-aprovacao).

### `HOT007` · Registro de hotfix alterado {#hot007}

**Severidade:** block · **Dispensável:** não

PR comum que cria, apaga ou altera `.hermes/hotfix/<N>.yml` além de preencher o `posmortem_url` vazio com `https://...`.

**O que fazer:** num PR comum, só preencha o `posmortem_url` vazio do registro; volte qualquer outra mudança em `.hermes/hotfix/`.

### `HOT008` · PR urgente diferente do esperado {#hot008}

**Severidade:** block · **Dispensável:** não

PR urgente diferente do que o Hermes abriria: registro inválido, arquivo além do registro e, por target, do `kustomization.yaml` e do `hermes-origem.yaml`, overlay que muda mais que a imagem do registro, ou PR de origem que não é um `hotfix/` mergeado pelo declarante. Só sem `HOT008` os digests do registro dispensam a candidata no `REL002`.

**O que fazer:** não edite o PR urgente: feche-o e deixe o Hermes abrir de novo a partir do PR `hotfix/` mergeado. Veja [Corrigir produção com hotfix](../guias/hotfix.md).

### `HOT009` · Hotfix configurado sem efeito {#hot009}

**Severidade:** warn · **Dispensável:** —

`ciclo.hotfix` escrito, mas sem efeito: falta `hotfix_pr` em `ciclo.canais` ou um ambiente de produção. Aparece também no `hermes validate` e no `hermes doctor`.

**O que fazer:** complete a configuração (`hotfix_pr` em `ciclo.canais` e um ambiente de produção) ou apague o `ciclo.hotfix`.

## Linha de manutenção

Só com as [linhas de manutenção](../guias/linha-de-manutencao.md) ligadas (desligadas por padrão).
Todas são conferidas contra a `main`, que governa a linha.

### `LIN001` · Nome de linha de manutenção inválido {#lin001}

**Severidade:** block · **Dispensável:** não

PR ou push em `release/` com nome fora de `release/<alvo>/X.Y` (ou `release/X.Y` para o target na raiz), target inexistente ou hotfix desligado na `main`.

**O que fazer:** use o nome `release/<target>/X.Y` (ou `release/X.Y` para o target na raiz) e confira se o hotfix está ligado na `main`. Veja [Corrigir só a versão em produção](../guias/linha-de-manutencao.md).

### `LIN002` · Linha de manutenção fora do formato {#lin002}

**Severidade:** block · **Dispensável:** não

A linha não nasceu do commit de uma tag da série, a série avançou fora dela, tem commit de merge ou commit que não entrou por PR para a linha.

**O que fazer:** recrie a linha a partir da tag da série e faça cada mudança por PR, sem merge commits. Veja [Corrigir só a versão em produção](../guias/linha-de-manutencao.md#passo-a-passo).

### `LIN003` · Mudança na linha que não é PATCH {#lin003}

**Severidade:** block · **Dispensável:** não

A mudança (ou o commit da `main` que ela traz) não é PATCH.

**O que fazer:** na linha, só correções: use um título `fix` sem `!`. Funcionalidade nova vai pela `main`.

### `LIN004` · Cherry-pick sem origem na main {#lin004}

**Severidade:** block · **Dispensável:** não

Falta `(cherry picked from commit <sha>)` no corpo do PR, ou o commit não está na `main`, já está na linha ou é um merge.

**O que fazer:** faça o cherry-pick com `git cherry-pick -x <sha>` de um commit que já está na `main`, para o corpo do PR trazer a origem.

### `LIN005` · Arquivo fora do target da linha {#lin005}

**Severidade:** block · **Dispensável:** não

Arquivo fora do target da linha (e das bibliotecas dele), ou que o commit da `main` não mudou.

**O que fazer:** deixe no PR só os arquivos do target da linha (e das bibliotecas dele) que o commit da `main` mudou.

### `LIN006` · Configuração da linha diferente da main {#lin006}

**Severidade:** block · **Dispensável:** não

`hermes.yml`, `.github/`, `.hermes/waivers.yml` ou CODEOWNERS diferentes dos da `main`, ou outra versão do engine.

**O que fazer:** volte `hermes.yml`, `.github/`, `.hermes/waivers.yml` e CODEOWNERS para os da `main`: a linha não muda configuração.

### `LIN007` · Linha com menos proteção que a main {#lin007}

**Severidade:** block · **Dispensável:** não

A linha tem menos proteção que a `main`. A plataforma roda `hermes setup org --apply`.

**O que fazer:** peça à plataforma para rodar `hermes setup org --apply`.

### `LIN008` · A entrega rebaixaria a produção {#lin008}

**Severidade:** block/warn · **Dispensável:** não

A entrega rebaixaria ou trocaria a produção (bloqueia a entrega; no PR para a linha é aviso). Também: PR de produção da `main` sem a correção que a linha já levou.

**O que fazer:** confira se a linha não leva a produção a uma versão mais antiga e se a correção que a linha já levou está também na `main`.

### `LIN009` · Linhas de manutenção sem efeito {#lin009}

**Severidade:** warn · **Dispensável:** —

`ciclo.linhas_de_manutencao: true` sem hotfix ligado ou sem `release/**` no caller.

**O que fazer:** ligue o hotfix e inclua `release/**` no caller, ou desligue `ciclo.linhas_de_manutencao`.

### `LIN010` · Cherry-pick adaptado {#lin010}

**Severidade:** warn · **Dispensável:** —

O cherry-pick foi adaptado: o diff não é igual ao do commit da `main`.

**O que fazer:** revise o diff com atenção: a adaptação do cherry-pick merece um olhar a mais na revisão.

## Engine e modo desenvolvimento

### `ENG001` · Gates ainda não executados {#eng001}

**Severidade:** info

Gates do nível ainda não executados por esta versão do engine.

**O que fazer:** nada: os gates ainda não executados aparecem quando o engine passar a rodá-los.

### `DEV001` · Modo desenvolvimento ativo {#dev001}

**Severidade:** warn

Modo desenvolvimento ativo (da org ou, desde a `hermes/v0.27.0`, só deste repositório): o autor pode aprovar a própria promoção via `hermes:aprovado`.

**O que fazer:** nada, enquanto o projeto está no começo. Lembre que a produção real pede a aprovação de outra pessoa; veja [Modo desenvolvimento](../guias/modo-dev.md).

### `DEV002` · Modo desenvolvimento expirado {#dev002}

**Severidade:** warn

Modo desenvolvimento expirado: ignorado.

**O que fazer:** renove o modo num PR (se a org permitir) ou siga sem ele. Veja [Renovar](../guias/modo-dev.md#renovar-e-o-total-acumulado).

### `DEV003` · Modo desenvolvimento longo demais {#dev003}

**Severidade:** warn

Modo desenvolvimento com validade acima de 90 dias: ignorado.

**O que fazer:** diminua a validade do `modo_dev` para até 90 dias.

### `DEV004` · Modo dev no repositório não permitido {#dev004}

**Severidade:** warn

`modo_dev` no `hermes.yml`, mas a org não permite o modo por repositório (`governanca.modo_dev_no_repo`): ignorado (desde a `hermes/v0.27.0`).

**O que fazer:** apague o `modo_dev` do `hermes.yml` ou peça à plataforma para permitir o modo por repositório.

### `DEV005` · Modo dev do repositório esgotado {#dev005}

**Severidade:** warn

O modo dev deste repositório já usou o total acumulado (`governanca.modo_dev_total_dias`, padrão 180): ignorado. Renovar não reinicia (desde a v0.33.0).

**O que fazer:** apague o `modo_dev` do `hermes.yml`: o repositório já usou todo o tempo permitido. Veja [Renovar](../guias/modo-dev.md#renovar-e-o-total-acumulado).

## `CMT001`: o título do PR

O título precisa casar com `<tipo>(<escopo>)!: <descrição>`:

- `tipo` em minúsculas, um de `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`,
  `build`, `ci`, `chore`, `revert`;
- `(<escopo>)` opcional: letras, números, `.`, `_`, `/`, `,` e `-`, sem espaços (vários
  targets separados por vírgula: `feat(loja-api,web-portal): ...`);
- `!` opcional, para quebra de compatibilidade;
- `: ` (dois-pontos e espaço) e uma descrição que não começa com espaço.

O achado aparece em PRs (eventos `pull_request` e `pull_request_review`). Para corrigir, edite o
título: o caller escuta `pull_request: edited` e o `Hermes CI` é reavaliado. Faz parte do gate
`compliance`, então bloqueia em qualquer nível e modo.

## `ENV001`: ambiente congelado

Desde a v0.23.0, um ambiente em `ciclo.entrega.pausar` não recebe mudança nem por um PR que já
estava aberto antes do congelamento. Desde a v0.24.0, com a fila de merge ligada, isso vale até
para um PR que já estava verde: a fila roda o `ENV001` de novo contra a `main` atual. No CI do PR, o Hermes olha cada arquivo alterado e descobre
de qual ambiente ele é:

| Arquivo alterado | Ambiente |
|---|---|
| `infra/kubernetes/kustomize/<alvo>/overlays/<env>/...` | o `<env>` do caminho |
| `infra/releases/candidata-<N>.yaml` | o campo `para` da candidata |
| `infra/releases/aceite-candidata-<N>.yaml` | o `para` da candidata `<N>` |

Se esse ambiente está em `ciclo.entrega.pausar` no `hermes.yml` da **branch base**, o achado
bloqueia (classe POLICY, não dispensável). Desde a v0.33.0, mudar a `base/` ou um componente que
muda o **render** do ambiente congelado também conta. Descongelar no próprio PR não adianta, porque a
governança vem da base: tire o ambiente de `pausar` num PR só com essa mudança e, depois do
merge, atualize a branch do PR bloqueado para o CI rodar de novo.

- **Exceção: rollback.** O PR de rollback aberto pelo Hermes passa, porque devolve o ambiente a
  uma versão que ele já usou. O Hermes exige as duas marcas juntas: título começando com
  `hermes: rollback` e branch começando com `hermes/rollback-`. Desde a v0.32.0, exige também que cada digest já tenha estado no ambiente.
  Esse digest também não pode estar em quarentena (`QUA001`).
  Em produção, o rollback continua
  precisando da aprovação (`PRD001`).
- **Quando roda.** Só quando o CI do PR roda depois do congelamento: um push, uma edição do
  título, uma revisão ou uma atualização da branch. O PR de produção sempre passa por isso,
  porque a aprovação dispara o CI. Um PR de ambiente não produtivo com o check verde de antes do
  congelamento ainda pode ser mergeado sem nova execução.
- **Fila de merge.** Desde a v0.24.0, a fila (`merge_group`) descobre o PR e roda a regra de novo
  contra a `main` atual.

## Como um waiver dispensa um achado

O waiver ativo (`.hermes/waivers.yml` da branch base) tem `regra` igual ao nome de um gate
executado (`test`, `sast`, `vulnerability`, `sca`, `sbom`) e `alvo` igual ao caminho de um
target, ou nenhum `alvo` para valer no repositório inteiro. O achado continua no relatório, como
`info`, com "dispensado por waiver de <dono> até <data>", e o gate fica `waived`. Achados não
dispensáveis (coluna acima, incluindo os de `signature`) e vulnerabilidades CRITICAL nunca são
dispensados.

As garantias trunk-based (desde a v0.41.0) têm waiver pelo **nome da regra**, só para o
repositório inteiro (sem `alvo`; com `alvo`, não dispensa nada): `branch-longa` (`TBD001`), `pr-grande` (`TBD002`) e
`main-vermelha` (`TBD003`). O achado fica `info`, com o mesmo "dispensado por waiver de <dono> até
<data>". Veja [Pedir um waiver](../guias/waivers.md#garantias-trunk-based).

As regras de banco (desde a v0.42.0) também: `changeset-alterado` (`DB001`), `sem-rollback`
(`DB002`), `destrutivo` (`DB003`) e `fora-da-pasta` (`DB004`), só para o repositório inteiro (sem
`alvo`). `DB005` e `DB006` não têm waiver.
