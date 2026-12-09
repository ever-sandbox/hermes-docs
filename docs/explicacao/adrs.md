# Decisões (ADRs)

## O que é uma ADR?

**ADR** quer dizer *Architecture Decision Record*: registro de decisão de arquitetura. É um texto
curto que responde três perguntas:

1. **Contexto:** qual era o problema?
2. **Decisão:** o que escolhemos fazer?
3. **Consequências:** o que ganhamos e o que passa a custar?

Pense na ata de uma reunião de condomínio. Daqui a dois anos, quando alguém perguntar "por que a
garagem fecha às 22h?", a resposta está na ata, e não na memória de quem estava lá.

Quando você estranhar algum comportamento do Hermes ("por que não posso mudar o `hermes.yml` no
mesmo PR do código?"), a resposta quase sempre está numa ADR.

## Como uma ADR nasce e morre

```mermaid
flowchart LR
    P["Problema real"] --> PR["PR no engine com a<br/>ADR seguinte da numeração"]
    PR --> R["Revisão"]
    R --> A["Aceita<br/>e nunca mais editada"]
    A --> N["Mudou de ideia?<br/>Nova ADR substitui a antiga"]
```

Uma ADR aceita **não é editada**. Se a decisão muda, escreve-se uma ADR nova que substitui a
anterior. Assim o histórico fica inteiro.

As ADRs do Hermes ficam no engine, em
[`docs/adr/`]({hermes_github}/hermes-engine/tree/main/docs/adr).

## As decisões do Hermes

| # | Decisão | Em linguagem simples |
|---|---|---|
| [0001]({hermes_github}/hermes-engine/blob/main/docs/adr/0001-orquestrador-fino.md) | Orquestrador fino, lógica no engine | O GitHub Actions só dispara. Cada `run:` é uma chamada ao `hermes` e toda decisão é Python testável. |
| [0002]({hermes_github}/hermes-engine/blob/main/docs/adr/0002-contratos-unicos.md) | Contratos únicos gerados dos modelos | Um arquivo por propósito. Os JSON Schemas saem dos modelos e são conferidos no CI. |
| [0003]({hermes_github}/hermes-engine/blob/main/docs/adr/0003-governanca-da-base.md) | Governança lida da branch base | Num PR, as regras vêm da base. O PR não afrouxa a própria prova. |
| [0004]({hermes_github}/hermes-engine/blob/main/docs/adr/0004-so-endurece.md) | Política "só endurece" entre org e repo | Vale o mais rígido entre o piso da org e o repo. Pedir menos gera `POL001`. |
| [0005]({hermes_github}/hermes-engine/blob/main/docs/adr/0005-sem-org-fixa.md) | Nenhum nome de org no código | Tudo que é da org mora no `hermes-org.yml`. O guard `literals` reprova termos proibidos. |
| [0006]({hermes_github}/hermes-engine/blob/main/docs/adr/0006-status-hermes-ci.md) | "Hermes CI" como commit status publicado pelo engine | Um nome fixo de check em todo repo, publicado sempre. Job pulado não aprova. |
| [0007]({hermes_github}/hermes-engine/blob/main/docs/adr/0007-promocao-por-pr.md) | Promoção por PR de digest | Ambiente é um digest escrito no overlay. Cada promoção é um PR com o mesmo digest. |
| [0008]({hermes_github}/hermes-engine/blob/main/docs/adr/0008-modo-desenvolvimento.md) | Modo desenvolvimento (autoaprovação temporária) | Por no máximo 90 dias, a etiqueta `hermes:aprovado` vale como aprovação de produção, com o aviso `DEV001`. |
| [0009]({hermes_github}/hermes-engine/blob/main/docs/adr/0009-ids-do-padrao-de-monorepo.md) | IDs e descoberta de targets pelo padrão de monorepo | Os IDs são `<target>`, `<bc>-<sub>` e `<lib>`. No .NET, a `.sln` define o target. |
| [0010]({hermes_github}/hermes-engine/blob/main/docs/adr/0010-smoke-e-rollback.md) | Smoke depois da promoção e rollback por PR | Depois de promover, o Hermes testa se o app sobe. Se falhar, abre o PR de rollback e para a cadeia. Desde a v0.34.0, só o que a promoção mudou é testado e revertido. Desde a v0.35.0, com a implantação confirmada, o smoke espera o cluster aplicar. |
| [0011]({hermes_github}/hermes-engine/blob/main/docs/adr/0011-assinatura-de-imagens.md) | Assinatura keyless das imagens e verificação na promoção | O build põe um "lacre" (`cosign`) em cada imagem, e todo PR de overlay confere o lacre. |
| [0012]({hermes_github}/hermes-engine/blob/main/docs/adr/0012-candidata-e-aceite.md) | Candidata e aceite (UAT) antes da produção | Um pacote congelado é aceito por uma pessoa antes de prod (`ACE001`, `REL001`, `REL002`). |
| [0013]({hermes_github}/hermes-engine/blob/main/docs/adr/0013-semver-por-target.md) | SemVer por target a partir dos commits | A versão sai dos Conventional Commits. Liberar cria a tag Git, a tag de imagem e a Release. Desde a v0.36.0, a candidata e o PR de produção avisam quando a versão já foi liberada com outro conteúdo (`REL003`). Desde a v0.40.0, versão é conteúdo ([0033]({hermes_github}/hermes-engine/blob/main/docs/adr/0033-versao-e-conteudo.md)): a reconstrução `vX.Y.Z+build.N` da v0.37.0 saiu. |
| [0014]({hermes_github}/hermes-engine/blob/main/docs/adr/0014-cache-por-conteudo.md) | Imagem reaproveitada pelo hash de conteúdo | Se o conteúdo do target não mudou, a imagem é reaproveitada. Mudar configuração não reconstrói. |
| [0015]({hermes_github}/hermes-engine/blob/main/docs/adr/0015-imagem-com-id-do-target.md) | Imagem com o ID do target | A imagem se chama `<registry>/<alvo>` (por exemplo `ghcr.io/acme/loja-api`), sem o nome do produto na frente. |
| [0016]({hermes_github}/hermes-engine/blob/main/docs/adr/0016-squash-congelamento-e-docs.md) | Squash pelo PR, ambiente congelado e docs fora do hash | O título do PR vira o assunto do commit e a descrição vira o corpo (com o `Versao:`). Ambiente congelado barra até PR já aberto (`ENV001`), menos o rollback do Hermes. A documentação de qualquer target não reconstrói a imagem. |
| [0017]({hermes_github}/hermes-engine/blob/main/docs/adr/0017-identidade-visual-nos-prs.md) | Identidade visual do Hermes nos PRs | Tudo o que o Hermes escreve no GitHub tem o mesmo visual e diz de qual organização é. O relatório do CI vira um comentário no PR, atualizado a cada execução. |
| [0018]({hermes_github}/hermes-engine/blob/main/docs/adr/0018-fila-de-merge.md) | Fila de merge reavalia o PR contra a main atual | Antes de entrar, o PR roda o `Hermes CI` de novo contra a `main` de agora. Um PR verde de ontem não entra quebrando a regra de hoje. |
| [0019]({hermes_github}/hermes-engine/blob/main/docs/adr/0019-promocao-sob-demanda.md) | Promoção sob demanda pelo workflow_dispatch | Dá para pedir uma promoção (pelo portal ou pelo Actions). O pedido só abre o PR, com os mesmos gates. |
| [0020]({hermes_github}/hermes-engine/blob/main/docs/adr/0020-hotfix.md) | Hotfix: correção urgente direto para produção | Um PR `hotfix/` e, depois do merge, um PR urgente para prod sem candidata, com aprovação de outra pessoa e pós-mortem obrigatório (`HOT001` a `HOT009`). |
| [0021]({hermes_github}/hermes-engine/blob/main/docs/adr/0021-build-no-pr.md) | Build da imagem sem publicar no PR | O PR já constrói a imagem, sem publicar. `Dockerfile` quebrado reprova antes do merge (`BLD001`). |
| [0022]({hermes_github}/hermes-engine/blob/main/docs/adr/0022-modo-dev-no-repo.md) | Modo desenvolvimento no repositório | Um projeto novo liga o próprio modo desenvolvimento no `hermes.yml`, se a org permitir (`DEV004`, senão). Vale depois do merge e sai com um PR que apaga o bloco. |
| [0023]({hermes_github}/hermes-engine/blob/main/docs/adr/0023-politicas-da-org.md) | Políticas da organização | As regras de uso do GitHub ficam fora do engine, em Rego no `hermes-politicas`. `hermes politicas auditar` só lê a org e chama o OPA; coleta incompleta nunca vira "conforme"; impor é com Terraform, regra a regra. |
| [0024]({hermes_github}/hermes-engine/blob/main/docs/adr/0024-notificacoes-no-teams.md) | Notificações no Teams | O Hermes avisa num canal do Teams quando algo precisa de ação ou deu errado. O endereço do canal é um secret. Avisar nunca muda o resultado da entrega. |
| [0025]({hermes_github}/hermes-engine/blob/main/docs/adr/0025-canais-do-teams-por-contexto.md) | Canais do Teams por contexto | Cada squad recebe no próprio canal os avisos dos seus targets. O padrão vem da org, o repositório ajusta e o target ajusta mais. |
| [0026]({hermes_github}/hermes-engine/blob/main/docs/adr/0026-linha-de-manutencao.md) | Linha de manutenção `release/X.Y` | Corrige só a versão que está em produção, sem levar o resto da `main`. Desligada por padrão (`LIN001` a `LIN010`). |
| [0027]({hermes_github}/hermes-engine/blob/main/docs/adr/0027-github-apps.md) | GitHub Apps no lugar do PAT | Três Apps, cada um com o mínimo de permissão e token que dura no máximo uma hora. O PAT vira reserva, que a org pode proibir. Desde a v0.34.0, o App Leitura permite um `.github` privado. |
| [0028]({hermes_github}/hermes-engine/blob/main/docs/adr/0028-entrega-reconciliada.md) | Entrega calculada da main, sem perda nem regressão | O que falta entregar sai do Git na hora da entrega: push que falhou é retomado, PR novo não descarta o antigo, execução velha não desfaz a nova. Digest tirado por rollback fica em quarentena (`QUA001` a `QUA003`). Desde a v0.34.0, cada PR do Hermes é um commit só. Desde a v0.36.0, as branches `hermes/*` de PRs já fechados são apagadas. |
| [0029]({hermes_github}/hermes-engine/blob/main/docs/adr/0029-cache-e-producao-conferidos.md) | Cache com prova e produção conferida pelo render | Imagem só é reaproveitada com prova de que a `main` a construiu (`CAC001`). Produção é o que o overlay renderiza, e não só os arquivos dele (`CFG011`, `CFG015`). |
| [0030]({hermes_github}/hermes-engine/blob/main/docs/adr/0030-quem-pode-aprovar.md) | Quem pode aprovar: quatro olhos e ciclo protegido pela org | Quem pediu, empurrou ou escreveu não aprova. Afrouxar o ciclo ou renovar o modo dev pede alguém da org (`GOV010`), e o modo dev tem total acumulado (`DEV005`). |
| [0031]({hermes_github}/hermes-engine/blob/main/docs/adr/0031-implantacao-confirmada.md) | Implantação confirmada pelo GitHub Deployments | Ligada, o Hermes espera o CD avisar que aplicou a promoção antes do smoke, do próximo passo e da Release. Sem o aviso, para com `DPL001`, sem rollback automático. Desligada por padrão. |
| [0032]({hermes_github}/hermes-engine/blob/main/docs/adr/0032-um-job-por-gate.md) | Um job por gate, com saída completa e status que diz o gate | Desde a v0.40.0. Cada gate roda no seu job, com resumo, log inteiro e anotações próprios. A Política avalia as regras em segundos, o Relatório junta tudo e o `Hermes CI` diz o gate e a regra que falharam; esperar aprovação fica `pending`, não `failure`. |
| [0033]({hermes_github}/hermes-engine/blob/main/docs/adr/0033-versao-e-conteudo.md) | Versão é conteúdo, imagem é digest | Desde a v0.40.0. Mudou arquivo do target, a versão sobe pelo menos PATCH, mesmo com `chore:`. Imagem só reconstruída fica com a mesma versão, sem tag nem Release novos; conteúdo novo com versão já liberada recebe a próxima versão livre. As pessoas veem só `vX.Y.Z-rc.N` e `vX.Y.Z`. |
| [0034]({hermes_github}/hermes-engine/blob/main/docs/adr/0034-promocao-legivel.md) | Promoção legível, com os 5 PRs | Desde a v0.40.0. Os 5 PRs (código, dev, homolog, candidata, prod) ficam, e cada um se explica: o PR de código ganha o comentário **Caminho até produção**, o título dos PRs do Hermes ganha a etapa e as versões, o corpo diz quem aprova, o que vem depois e como voltar atrás, e o `hermes ambientes` mostra o que roda em cada ambiente. |
| [0035]({hermes_github}/hermes-engine/blob/main/docs/adr/0035-garantias-trunk-based.md) | Garantias trunk-based e métricas DORA | Desde a v0.41.0. Branch curta (`TBD001`, padrão 3 dias), PR pequeno (`TBD002`, padrão 400 linhas) e, com a `main` vermelha, só `fix`/`revert` (`TBD003`). Começam em aviso; a org decide quando bloqueiam, com o relatório "teriam bloqueado" do `hermes metricas` (lead time, entregas, taxa de falha e MTTR). |
| [0036]({hermes_github}/hermes-engine/blob/main/docs/adr/0036-ciclo-de-vida-e-operacao.md) | Ciclo de vida e operação do próprio Hermes | Desde a v0.42.0. Versões novas do engine chegam aos repositórios por PR, em anéis (`hermes bump`); mudar o `hermes-org.yml` mostra antes o efeito em cada repositório (`hermes org simular`); e, se o próprio Hermes cair, um time de emergência pode entrar na `main` sem PR, com pós-mortem obrigatório (quebra-vidro). Adendo de 09/12/2026: o E2E do engine só roda por disparo manual; cada versão é validada no ciclo real dos sandboxes do anel 0. |
| [0037]({hermes_github}/hermes-engine/blob/main/docs/adr/0037-migracoes-de-banco-no-argo.md) | Migrações de banco (Liquibase) rodadas pelo Argo CD | Desde a v0.42.0. A migração vira uma imagem (`<target>-banco`) promovida junto com a aplicação, e o Argo CD a roda num Job **antes** da aplicação nova subir: se falha, a versão antiga continua no ar. O PR avisa sobre changeSet alterado, sem rollback ou destrutivo (`DB001`–`DB006`). Desde a v0.43.0, o componente traz o marcador `<target>-banco-versao`, que faz o Argo CD rodar a migração quando só ela muda (`DB007` avisa da cópia antiga). |
| [0040]({hermes_github}/hermes-engine/blob/main/docs/adr/0040-fila-de-merge-por-repositorio.md) | Fila de merge escolhida pelo repositório | Desde a v0.45.0. `fila_de_merge` no `hermes.yml` liga ou desliga a fila daquele repositório (o pedido de repositório também escolhe); sem o campo, vale a da org. A org pode tirar a escolha dos repositórios (`governanca.fila_de_merge_no_repo: false`). O squash vale sempre. |
| [0039]({hermes_github}/hermes-engine/blob/main/docs/adr/0039-imagem-por-repositorio.md) | Imagem com o nome do repositório | Desde a v0.44.0. A imagem se chama `<registry>/<repositório>/<alvo>` (por exemplo `ghcr.io/acme/loja/loja-api`): o ID do target só precisa ser único no repositório. Overlays antigos seguem funcionando: a promoção mantém o nome que a base usa e grava a imagem nova em `newName`. |
| [0038]({hermes_github}/hermes-engine/blob/main/docs/adr/0038-criacao-de-repositorios.md) | Criação de repositórios pelo Hermes | Desde a v0.43.0. O `hermes novo` cria o repositório inteiro a partir de um pedido em JSON, no padrão e seguro desde o primeiro commit (squash, push protection, Dependabot, CODEOWNERS, skills de IA). O portal abre o pedido como issue no `.github`; um admin da plataforma que não seja quem pediu aceita com `/aprovar`, e o Hermes cria o repositório e abre o PR de governança. |

## Onde cada ADR é explicada aqui

| ADRs | Página |
|---|---|
| 0001, 0002, 0004, 0005, 0006 | [Arquitetura](arquitetura.md) |
| 0003 | [Governança lida da base](governanca-da-base.md) |
| 0007, 0010, 0017 | [Promoção por PR](promocao-por-pr.md) |
| 0008, 0022 | [Modo desenvolvimento](../guias/modo-dev.md) |
| 0009, 0015, 0016 | [Os padrões da plataforma](../comece-aqui/padroes.md) |
| 0011 | [Assinatura das imagens](assinatura.md) |
| 0012 | [Candidata e aceite](candidata-e-aceite.md) |
| 0013 | [SemVer por target](semver-por-target.md) |
| 0014, 0016 | [Cache por conteúdo](cache-por-conteudo.md) |
| 0017 | [Diagnosticar o Hermes CI](../guias/diagnosticar-hermes-ci.md#como-ler-o-comentario-do-hermes-no-seu-pr) e [hermes-org.yml](../referencia/hermes-org-yml.md#identidade-como-o-hermes-se-apresenta) |
| 0018 | [O ciclo do Hermes](../comece-aqui/o-ciclo.md#3-merge-na-main) |
| 0019 | [Promover pelo portal](../guias/promover-sob-demanda.md) |
| 0020 | [Corrigir produção com hotfix](../guias/hotfix.md) |
| 0021 | [Diagnosticar o Hermes CI](../guias/diagnosticar-hermes-ci.md#bld001-o-build-da-imagem-falhou) |
| 0024, 0025 | [Receber avisos no Teams](../guias/teams.md) |
| 0026 | [Corrigir só a versão em produção](../guias/linha-de-manutencao.md) |
| 0027 | [Criar os GitHub Apps](../guias/configurar-apps.md) e [Assinatura das imagens](assinatura.md) |
| 0028 | [Fazer rollback](../guias/rollback.md), [Liberar um digest em quarentena](../guias/liberar-quarentena.md) e [Promoção por PR](promocao-por-pr.md) |
| 0029 | [Cache por conteúdo](cache-por-conteudo.md#a-prova) e [Aprovar uma produção](../guias/aprovar-producao.md#mudou-a-base-tambem-e-producao) |
| 0030 | [Aprovar uma produção](../guias/aprovar-producao.md#quatro-olhos-quem-conta), [Governança lida da base](governanca-da-base.md#afrouxar-o-ciclo-pede-a-org) e [Modo desenvolvimento](../guias/modo-dev.md#renovar-e-o-total-acumulado) |
| 0031 | [Promoção por PR](promocao-por-pr.md#como-o-hermes-sabe-que-o-cluster-aplicou) e [Ver o deploy num cluster local](../guias/cluster-local.md#avisar-o-hermes-que-a-promocao-foi-implantada) |
| 0032 | [Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md) e [Workflows e caller](../referencia/workflows.md) |
| 0034 | [O ciclo do Hermes](../comece-aqui/o-ciclo.md#onde-esta-a-minha-mudanca), [Promoção por PR](promocao-por-pr.md#o-caminho-no-pr-de-codigo) e [CLI](../referencia/cli.md#hermes-ambientes) |
| 0023 | [Auditar as políticas da organização](../guias/politicas-da-org.md) |
| 0035 | [Os padrões da plataforma](../comece-aqui/padroes.md#as-quatro-promessas-e-quem-cobra-cada-uma), [Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md#avisos-trunk-based-tbd001-tbd002-e-tbd003), [Integrar com feature flag](../guias/feature-flags.md) e [Métricas (DORA)](../guias/metricas.md) |
| 0036 | [Atualizar a versão do engine](../operacao/versao-do-engine.md#saida-em-aneis-hermes-bump), [Quebra-vidro](../guias/quebra-vidro.md) e [CLI](../referencia/cli.md#hermes-org-simular) |
| 0037 | [Migrações de banco](../guias/migracoes-de-banco.md) e [Regras: Banco de dados](../referencia/regras.md#banco-de-dados) |
| 0038 | [Criar um repositório](../guias/criar-repositorio.md) e [Pedido de repositório (`hermes novo`)](../referencia/novo-repositorio.md) |
| 0040 | [Criar um repositório](../guias/criar-repositorio.md) e [`hermes.yml`](../referencia/hermes-yml.md) |
| 0039 | [Tags de imagem e Git](../referencia/tags.md#nome-da-imagem) e [Registry por repositório](../referencia/hermes-org-yml.md#registry-por-repositorio) |

## Quero propor uma decisão

Abra um PR no engine com a ADR seguinte da numeração (veja a última da tabela acima), no formato
**Contexto, Decisão, Consequências**.
