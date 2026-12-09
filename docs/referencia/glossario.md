# Glossário

As palavras que aparecem no Hermes, explicadas sem jargão e em ordem alfabética. Quando uma
palavra usa outra do glossário, ela tem link. Para ver as regras em ação, leia
[os padrões da plataforma](../comece-aqui/padroes.md).

## Termos oficiais {#termos-oficiais}

O Hermes aparece em vários lugares: o portal, o comentário do PR, os avisos do Teams, o CLI e esta
documentação. Para a mesma coisa ter o mesmo nome em todos eles, estes são os termos oficiais. A
lista também está em `tools/termos.json`, e o CI da documentação reprova as variantes da coluna
"Evite" quando aparecem fora de código.

| Termo oficial | Para quê | Evite |
|---|---|---|
| [target](#target) | Parte do repositório que se constrói, testa e implanta sozinha | "alvo" no texto (só em nomes de campo: `alvos`, `<alvo>`); "serviço" como sinônimo de target |
| [onda](#onda) | Grupo de targets do plano que roda junto | "wave" (só no campo `waves`) |
| [etapa](#etapa) | Cada passo do caminho até produção | "onda" para esses passos |
| [caminho até produção](#caminho-ate-producao) | O trajeto de uma mudança, do merge até produção | "trilha", "esteira" |
| [cadeia de promoção](#promocao) | O mecanismo que abre um PR de promoção depois do outro (explicação e referência) | — |
| [waiver](#waiver) | Exceção escrita a um gate ou regra, com dono e prazo. O verbo é **dispensar**: "dispensado por waiver" | "isenção"; "dispensa" como nome do pedido ou do arquivo |
| [Hermes CI](#hermes-ci) verde ou vermelho | O resultado do check obrigatório | "aprovado" ou "reprovado" para o CI |
| [aprovação](#aprovador) | A revisão de uma pessoa no PR (*Approve*) | "aprovado" para dizer que o CI passou |
| merge | Entrar o PR na branch: "faça o merge" | — |
| [candidata](#candidata) (rc) | O pacote congelado que vai para produção | "release candidate", fora da explicação da sigla `rc` |
| [aceite](#aceite-uat) | O "pode ir" de QA ou do negócio na candidata | "homologação" para o aceite (homolog é um ambiente) |
| [versão liberada](#liberacao) | Versão que chegou a produção, com tag e Release | — |
| exceto quem abriu o PR | Quem não pode aprovar o próprio PR ([quatro olhos](#quatro-olhos)) | "o autor não conta", "nunca o autor", "que não seja o autor" |
| [pós-mortem](#pos-mortem) | A análise depois de um incidente, hotfix ou quebra-vidro | "pós-morte" (só no nome da etiqueta do engine) |
| regra | O ID de um achado (`CFG001`, `TBD003`) | "código" para o ID |
| código de saída | O número de 0 a 4 com que um comando termina | — |

**Por que estes termos.** Cada um é o que o engine e o portal já usam mais, para que nenhuma
superfície tenha de mudar de nome:

- **target**, e não alvo: o portal e os títulos dos PRs dizem target; "alvo" ficou só nos nomes
  de campo do `hermes.yml` (`alvos`), que são contrato e não mudam.
- **waiver**, e não dispensa: o arquivo é `.hermes/waivers.yml` e o engine diz waiver em todas as
  mensagens. "Dispensar" fica como verbo, que é como o PR mostra ("dispensado por waiver").
- **onda**, e não etapa, para a ordem dos targets: a revisão sugeria "etapa", mas "etapa" já é o
  nome oficial dos passos do caminho até produção (`· etapa 3/5 ·` no título dos PRs). Usar a
  mesma palavra para as duas coisas confundiria.
- **caminho até produção** para o trajeto que a pessoa acompanha (é o nome do comentário no PR);
  "cadeia de promoção" continua como o nome do mecanismo, que é como o engine o chama no log
  (`cadeia de promoção suspensa`).
- **pós-mortem**: é a forma do dicionário. A etiqueta "pós-morte" do engine é um identificador e
  fica como está.

## Aceite (UAT)

A aprovação do PR da [candidata](#candidata) por alguém da lista `aceite` do ambiente de
produção (ou de `aprovadores`, se `aceite` estiver vazia), exceto quem abriu o PR e quem participou
da mudança ([quatro olhos](#quatro-olhos)). Sem aceite,
a regra `ACE001` trava. É o "ok, testei e pode ir" de quem representa o negócio.

## Achado

Cada coisa que o Hermes encontra numa execução: um teste que falhou, uma senha no código, uma
aprovação faltando. Todo achado tem um ID de [regra](regras.md) (como `SEC001`), um peso
(`block`, `warn` ou `info`) e um "como corrigir".

## Administrador do Hermes

Quem está listado em `administradores` no [hermes-org.yml](#hermes-orgyml): um login ou um time
no formato `org*time`. Só administradores veem o menu **Políticas** no portal, com o resultado da
[auditoria das políticas](#politica-da-organizacao); para os outros, as páginas respondem 404.
Desde a `hermes/v0.28.0`.

## Alvo

O mesmo que [target](#target), o termo oficial. A palavra em português aparece só em nomes de
campo e de pasta dos arquivos do Hermes (`alvos`, `<alvo>`); no texto, use target.

## Ambiente

Um lugar onde o software roda: `dev`, `homolog`, `prod`. No Hermes, um ambiente não é um
servidor nem uma branch: é uma pasta no Git,
`infra/kubernetes/kustomize/<alvo>/overlays/<ambiente>/`, que diz qual [digest](#digest) roda
ali. A ordem dos ambientes fica em `ciclo.ambientes` do [hermes.yml](#hermesyml).

## Ambiente congelado

Um ambiente listado em `ciclo.entrega.pausar` do [hermes.yml](#hermesyml). Enquanto estiver
lá, o Hermes não abre promoção, [candidata](#candidata) nem PR de produção para ele, nem para
uma candidata aberta antes do congelamento. A cadeia para ali; não pula para o ambiente
seguinte. Desde a v0.23.0, um PR já aberto que muda o ambiente congelado também reprova
(regra `ENV001`); só o [rollback](#rollback) do Hermes passa. Serve, por exemplo, para segurar
produção durante uma data crítica. Veja a
[ADR 0016](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0016-squash-congelamento-e-docs.md).

## Aprovador

Quem pode aprovar a ida para produção (`aprovadores` no `hermes.yml`). Pode ser um usuário do
GitHub (`maria-ops`) ou um time no formato `<org>*<time>` (`acme*leads`). Se a lista estiver
vazia, valem os aprovadores padrão da org. O autor do PR nunca conta (`PRD001`), nem quem participou da
mudança ([quatro olhos](#quatro-olhos)).

## Argo CD

A ferramenta que fica olhando o Git e aplica no cluster o que os [overlays](#overlay) dizem. O
Hermes não instala nada no cluster: ele muda o Git por PR, e o Argo CD faz o resto depois do
merge.

## Assinatura

Um selo digital que o Hermes coloca em cada [imagem](#imagem) que constrói (com cosign, sem
chave para guardar). Na promoção, o Hermes confere o selo: imagem construída fora dele não
entra. É como o lacre de um remédio. Gate `signature`, regras `SIG001` e `SIG002`.

## Autor dos PRs do Hermes

Quem o GitHub mostra como autor dos PRs que o Hermes abre (promoção, candidata, produção,
rollback, hotfix). Com o [GitHub App](#github-app) configurado (desde a v0.32.0), o autor é o App.
Sem ele, o Hermes usa o token [HERMES_PAT](#hermes_pat) e o autor é **a pessoa dona do token**. Isso importa porque o GitHub não deixa o autor aprovar o
próprio PR, e o Hermes também não conta a aprovação do autor (`ACE001`, `PRD001`, `HOT006`). Se
o token é seu, outra pessoa precisa aprovar, ou, num sandbox, use o
[modo desenvolvimento](#modo-desenvolvimento).

## Base (branch base)

A branch para onde o PR vai, normalmente a `main`. O Hermes lê as regras (`hermes.yml`,
`waivers.yml`) **dela**, não do seu PR. Assim um PR não consegue afrouxar as regras que o
avaliam. Veja [governança lida da base](../explicacao/governanca-da-base.md).

## Bounded context (bc)

Uma pasta que **agrupa** vários targets de uma mesma subaplicação, como
`apps/backend/catalogo/` com `api/` e `importador/` dentro. A pasta em si não é target. O ID de
cada um é `<bc>-<sub>`, por exemplo `catalogo-api`.

## Branch

Uma linha de trabalho paralela no Git. No Hermes, só a `main` vive muito tempo; o resto são
branches curtas (`feat/cupom-desconto`) que viram PR e somem depois do merge. Veja
[trunk-based](#trunk-based).

## Build sem publicar

O build da [imagem](#imagem) que o Hermes faz **no PR** (e na fila de merge), só para conferir
que o `Dockerfile` funciona. A imagem não vai para o [registry](#registry), não ganha tag nem
assinatura (desde a v0.26.0). Se o build falha, o PR reprova com `BLD001`, antes do merge. Para
reproduzir: `docker build -f <target>/Dockerfile .` na raiz do repositório. Não confunda com o
[build único](#build-unico), que publica a imagem depois do merge.

## Build único

A regra de construir cada [imagem](#imagem) **uma vez só**, no merge na `main`, e usar essa
mesma imagem em todos os ambientes. Se o conteúdo do target não mudou, o Hermes nem reconstrói:
reaproveita a imagem pelo [hash de conteúdo](#hash-de-conteudo).

## Caller

O arquivo pequeno `.github/workflows/hermes.yml` que fica no seu repositório. O nome vem do
inglês *call* (chamar): ele só "chama" o
[workflow reutilizável](#workflow-reutilizavel) do engine. É como um interruptor: a fiação toda
está no engine.

## Caminho até produção

O comentário que o Hermes mantém no seu PR de código depois do merge (desde a v0.40.0). Mostra
em que **etapa** a mudança está (`código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○`), a
versão de cada target e o próximo passo: o número do PR e quem precisa agir. No ciclo padrão são
5 etapas, uma por PR; os PRs do Hermes trazem a etapa no título (`· etapa 3/5 ·`). Nunca segura a
entrega. Veja [onde está a minha mudança](../comece-aqui/o-ciclo.md#onde-esta-a-minha-mudanca).

## Candidata

O conjunto congelado de [digests](#digest) que vai para produção, gravado em
`infra/releases/candidata-<N>.yaml`. O Hermes a cria quando algo novo chega no ambiente
anterior à produção, e ela leva só os targets cujo digest ali é diferente do de produção. Cada
imagem ganha o rótulo `vX.Y.Z-rc.N` (só `rc.N`, se o target não tem versão). Depois do merge, o arquivo nunca muda
(`REL001`).

## Catálogo (catalog-info.yaml)

O arquivo que cadastra um serviço no catálogo do Backstage: nome, dono, links. Fica na pasta do
target. Desde a v0.23.0, o `catalog-info.yaml` no topo da pasta de qualquer target fica fora do
[hash de conteúdo](#hash-de-conteudo): mudá-lo não gera imagem nem versão nova.

## Catálogo de políticas (catalogo.yml)

O arquivo, escrito por pessoas, com a [política da organização](#politica-da-organizacao): o
código e a versão da política, os parâmetros da org e a lista de regras (`GOV-REPO-001`, por
exemplo), cada uma com nível (`DEVE`, `DEVERIA`, `PODE`), o porquê e qual checagem em
[Rego](#opa-e-rego) a confere. O catálogo real tem dados internos e fica num lugar privado. Não
confundir com o [catálogo do Backstage](#catalogo-catalog-infoyaml). Veja
[Auditar as políticas da organização](../guias/politicas-da-org.md).

## Check

Um resultado que aparece no PR (verde, vermelho ou amarelo). O Hermes publica vários, mas só um
é obrigatório para o merge: o [Hermes CI](#hermes-ci).

## Code owners (CODEOWNERS)

O arquivo `.github/CODEOWNERS` diz qual time revisa cada pasta. O GitHub pede a revisão dessas
pessoas automaticamente quando o PR mexe na pasta delas.

## Comentário do Hermes

O comentário que o Hermes deixa no seu PR a cada execução do CI (desde a v0.22.0), sempre o
mesmo, atualizado: veredito, bloqueios com "como corrigir", avisos, gates e, recolhidos, plano,
versões e informações. Nunca muda o resultado do check e não aparece em PR de fork. Veja
[como ler o comentário](../guias/diagnosticar-hermes-ci.md#como-ler-o-comentario-do-hermes-no-seu-pr).

## Compliance

O gate que confere se o repositório segue as regras do próprio Hermes: contratos válidos,
overlays só com digest, aprovações de produção, waivers dentro do prazo. **Trava sempre**, em
qualquer nível e modo.

## Conformidade (conformidade.json)

O quanto a org segue a [política da organização](#politica-da-organizacao). O
`conformidade.json` é o relatório da auditoria: cada regra do
[catálogo](#catalogo-de-politicas-catalogoyml) com um status (`conforme`, `nao_conforme`,
`a_verificar`...) e os achados (o que está fora e onde). Quem gera é o [OPA](#opa-e-rego). Desde a
v0.33.0, diz também se a coleta foi completa, até quando vale e com que regras foi feito.

## Conventional Commits

O padrão de mensagem de commit `<tipo>(<escopo>): <descrição>`, por exemplo
`feat(loja-api): desconto por cupom`. O Hermes lê essas mensagens para calcular a
[SemVer](#semver) de cada target: `feat` sobe MINOR, `fix` sobe PATCH, `!` ou
`BREAKING CHANGE` sobe MAJOR. Desde a v0.21.0, o **título do PR** precisa seguir esse padrão
(regra `CMT001`), porque ele vira a primeira linha do commit do [squash](#squash).

## Dagger

A ferramenta que o Hermes usa para rodar build, testes e verificações dentro de contêineres. Por
causa dele, o mesmo comando roda igual no seu computador e no CI. Você não precisa instalar o
SDK de cada linguagem para reproduzir uma falha.

## DEV001

O aviso que aparece em **toda** execução do Hermes enquanto o
[modo desenvolvimento](#modo-desenvolvimento) está ligado, na org ou só no repositório (aí o
texto diz "DESTE REPOSITÓRIO"). Não trava nada: só lembra que a etiqueta `hermes:aprovado` está
valendo como aprovação. Some quando o modo é desligado ou expira.

## Digest

A impressão digital de uma [imagem](#imagem): um código `sha256:...` calculado a partir do
conteúdo. Se um único byte muda, o digest muda. Por isso todo ambiente aponta para um digest,
nunca para uma [tag](#tag), que pode ser movida.

## Dockerfile

A receita para montar a [imagem](#imagem) de um target. Se um target tem `Dockerfile`, ele
publica imagem e pode ir para um ambiente; aí também precisa da `base/` do
[Kustomize](#kustomize) (`CFG012`). Biblioteca sem `Dockerfile` só é testada.

## Engine

O `hermes-engine`: o programa que decide tudo (o que rodar, se passa, para onde promover). O
GitHub Actions só dispara e mostra o resultado. Cada repositório usa uma versão fixa
(`hermes/vX.Y.Z`).

## Environment (GitHub Environment)

O cadastro de um ambiente nas configurações do repositório no GitHub. O Hermes cria um para cada
ambiente do `hermes.yml`, com o mesmo nome (`dev`, `homolog`, `prod`).

## Escopo

A parte entre parênteses na mensagem de commit: `feat(loja-api): ...`. No Hermes, o escopo é o
[ID do target](#id-do-target) afetado. Vários targets vão separados por vírgula.

## Estado desejado

O que cada ambiente deveria ter, calculado da `main` na hora da entrega: o que falta no primeiro ambiente
e o que difere entre um ambiente e o anterior. Por isso um push que falhou não se perde e uma execução
antiga não desfaz a nova. Desde a v0.33.0
([ADR 0028](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0028-entrega-reconciliada.md)).

## Etapa

Cada passo do [caminho até produção](#caminho-ate-producao): código, dev, homolog, candidata e
prod, um PR cada. Os PRs do Hermes trazem a etapa no título (`· etapa 3/5 ·`). Não confundir
com [onda](#onda), que é a ordem dos targets dentro de uma execução.

## Feature flag

Um `if` no código que liga ou desliga uma funcionalidade sem mudar o código, normalmente por uma
variável de ambiente. Permite levar para a `main` (e até para produção) um trabalho que ainda não
está pronto, **desligado**, e integrar todo dia em PRs pequenos. Depois que a funcionalidade está
ligada e estável, a flag é apagada. Veja [Integrar com feature flag](../guias/feature-flags.md).

## Fila de merge (merge queue)

Uma fila do GitHub em que os PRs prontos esperam a vez. Antes de entrar na `main`, cada PR é
testado de novo junto com a `main` de agora. Isso evita dois problemas: dois PRs que passam
sozinhos mas quebram a `main` juntos, e um PR que ficou verde antes de uma regra mudar (por
exemplo, antes de um ambiente ser congelado). A org decide se liga (`governanca.fila_de_merge`).

No Hermes, a fila testa **um PR por vez** e roda de novo as regras de PR (título, ambiente
congelado, aprovações, candidata). Se o PR sair da fila, abra o check `Hermes CI` dele para ver
o motivo. Desde a v0.24.0.

## Gate

Uma verificação automática que o código precisa atravessar, como um portão: `test`, `secrets`,
`sast`, `vulnerability` etc. O nome diz **o que** verifica, não qual ferramenta usa. Veja
[níveis e gates](niveis-e-gates.md).

## GHCR

GitHub Container Registry (`ghcr.io`): o [registry](#registry) do próprio GitHub, onde as
imagens ficam guardadas. Exemplo: `ghcr.io/acme/loja-api`.

## GitHub App

Uma identidade do GitHub que não é de ninguém: tem permissões próprias, é instalada só nos
repositórios escolhidos e emite tokens que duram no máximo uma hora. O Hermes usa três: Entrega,
Governanca e Leitura. É como um crachá de serviço, em vez do crachá de uma pessoa. Veja
[Criar os GitHub Apps](../guias/configurar-apps.md).

## GitHub Deployment

Um registro no repositório que diz "o commit tal foi aplicado no ambiente tal", com um estado
(`success`, `failure`, `error`). Quem cria é o CD (por exemplo, o Argo CD). Desde a v0.35.0, com
`implantacao.confirmar` ligado, o Hermes espera o `success` antes de seguir a cadeia (`DPL001`, se
não chega). Aparece na aba **Deployments** do repositório. Veja
[Como o Hermes sabe que o cluster aplicou](../explicacao/promocao-por-pr.md#como-o-hermes-sabe-que-o-cluster-aplicou).

## Hash de conteúdo

Uma impressão digital dos **arquivos** de um target e das bibliotecas que ele usa. Mesmos
arquivos, mesmo hash, mesma imagem: o build reaproveita a imagem já publicada, se há
[prova](../explicacao/cache-por-conteudo.md#a-prova) de que a `main` a construiu (desde a v0.33.0). Mudar só a configuração do repositório (`hermes.yml`, `infra/`, `.github/`) ou a
documentação (o `docs/`, o `mkdocs.yml` e o `catalog-info.yaml` no topo da pasta de qualquer
target, desde a v0.23.0) não muda o hash; mudar qualquer outro arquivo dentro da pasta do target
muda. Veja
[cache por conteúdo](../explicacao/cache-por-conteudo.md).

## Hermes CI

O único [check](#check) obrigatório para fazer merge. Fica verde só se tudo o que o plano exigia
rodou e passou. Se não aparecer, o merge continua travado. Ninguém tem bypass.

Desde a v0.40.0, cada gate roda num job próprio (`hermes / Segredos`, `hermes / Build e testes`...),
que aparece na lista de checks do PR, mas o merge depende só do `Hermes CI`. A descrição dele diz o
gate e a regra que falharam (`1 gate falhou: Segredos (SEC001)`) e fica amarela (pendente), não
vermelha, quando só falta uma aprovação. Veja
[Hermes CI vermelho](../guias/diagnosticar-hermes-ci.md).

## hermes-org.yml

A configuração da org inteira, num repositório central: [registry](#registry), versão padrão do
engine, aprovadores padrão, [piso](#piso) de segurança, limite de dias dos waivers e a
[identidade visual](#identidade-visual). Veja
[hermes-org.yml](hermes-org-yml.md).

## hermes-origem.yaml

Um arquivo que o Hermes escreve ao lado de cada [overlay](#overlay). Diz de onde veio aquele
digest: commit, execução, versão, [hash de conteúdo](#hash-de-conteudo), se foi assinado e, em produção, qual candidata o trouxe. Não
edite à mão.

## hermes.yml

O contrato do repositório com o Hermes, na raiz: ambientes e sua ordem, nível e modo de
segurança, smoke e versão do engine. Os targets não são listados ali. Veja
[hermes.yml v2](hermes-yml.md).

## HERMES_PAT

O secret da org com o token pessoal que o Hermes usa como **reserva** para abrir PRs, criar tags e
Releases, quando não há token de [GitHub App](#github-app). A org pode proibi-lo com
`governanca.permitir_pat: false` (desde a v0.32.0). Tem que ser um token de pessoa (ou de conta de serviço), e não o `GITHUB_TOKEN` do
Actions, porque PR aberto com o `GITHUB_TOKEN` não dispara o CI. Consequência: o dono do token
vira o [autor dos PRs do Hermes](#autor-dos-prs-do-hermes). O valor nunca passa pelo Hermes.

## Hotfix

Uma correção urgente que vai **direto para produção**, sem candidata e sem aceite (desde a
v0.26.0). Você abre um PR da branch `hotfix/<nome>` com título `fix(...): ... [INC-123]`; depois
do merge, o Hermes abre o PR urgente `hermes: hotfix <N> para prod`, que precisa da aprovação de
alguém em `ciclo.hotfix.aprovadores`. Fica um registro em `.hermes/hotfix/<N>.yml` e um prazo
para o [pós-mortem](#pos-mortem). Antes de um hotfix, considere o [rollback](#rollback). Veja
[Corrigir produção com hotfix](../guias/hotfix.md).

## ID do target

O nome único de um target no repositório, tirado do caminho: `apps/backend/loja-api/` vira
`loja-api`; `apps/backend/catalogo/api/` vira `catalogo-api`. O mesmo ID aparece na imagem, nos
overlays, nas tags e no escopo dos commits.

## Identidade visual

O visual comum de tudo o que o Hermes escreve no GitHub (desde a v0.22.0): cabeçalho com ícone,
"Hermes · <título>" e a organização; alertas coloridos do GitHub; tabelas; detalhes recolhidos;
e rodapé com a versão, a execução e a documentação. O nome da organização, o ícone e o link da
documentação vêm do bloco `identidade` do [hermes-org.yml](#hermes-orgyml). Veja a
[ADR 0017](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0017-identidade-visual-nos-prs.md).

## Imagem

O pacote pronto para rodar de um target (aplicação mais tudo que ela precisa), no formato de
contêiner. O nome é `<registry>/<ID>`, por exemplo `ghcr.io/acme/loja-api`.

## Kubernetes

A plataforma que roda os contêineres nos ambientes. O Hermes não fala com o cluster: ele muda
os arquivos do Kubernetes no Git, por PR.

## Kustomize

Uma ferramenta do Kubernetes que monta a configuração final juntando uma **base** (o que é igual
em todo ambiente) com um [overlay](#overlay) (o que muda em cada um). No Hermes, fica em
`infra/kubernetes/kustomize/<ID>/`.

## Lead time

O tempo do merge do PR na `main` até a mudança chegar em produção. Uma das
[métricas DORA](#metricas-dora).

## Liberação

O que acontece no merge do PR de produção: a tag Git `<alvo>/vX.Y.Z`, a tag `vX.Y.Z` na imagem
e o [GitHub Release](#release) com as notas da versão.

## Linha de manutenção

Uma branch `release/<alvo>/X.Y` que só recebe correções da versão que está em produção. Nasce de uma
tag, desligada por padrão. Veja [Corrigir só a versão em produção](../guias/linha-de-manutencao.md).

## Métricas DORA

Quatro números que medem a entrega de software: [lead time](#lead-time) (do merge até
produção), **entregas** (quantas vezes a produção recebeu versão nova), **taxa de falha**
(quantas entregas precisaram de rollback ou hotfix) e **MTTR** (quanto tempo levou para
consertar). O Hermes calcula com `hermes metricas`, desde a v0.41.0. Veja
[Métricas (DORA)](../guias/metricas.md).

## Modo (observe, warn, block)

Como o repositório reage quando um gate que travaria falha. `observe`: só registra, como uma
câmera. `warn`: avisa no PR, como uma placa. `block`: trava o merge, como uma cancela. Serve para
adotar os gates aos poucos. `compliance` e `secrets` travam em qualquer modo.

Por isso, em `observe`, um gate como `sast` pode aparecer com ❌ no comentário do Hermes e o
`Hermes CI` ficar verde: o gate **só observa**. O resultado fica registrado para o time corrigir
antes de subir para `warn` ou `block`.

## Modo desenvolvimento

Uma exceção temporária, com prazo de no máximo 90 dias, para quem está sozinho. Liga na org
inteira (`governanca.modo_dev`, para testar a plataforma) ou, desde a `hermes/v0.27.0`, só num
repositório (bloco `modo_dev` no `hermes.yml`, se a org permitir), para um projeto novo chegar a
produção com uma pessoa só. O do repositório tem um total acumulado (padrão 180 dias, `DEV005`, desde a
v0.33.0). Enquanto ativo, a etiqueta `hermes:aprovado` conta como aprovação de
produção, inclusive do autor, e toda execução mostra o aviso `DEV001`. Para sair, apague o bloco
num PR. Veja [modo desenvolvimento](../guias/modo-dev.md).

## Monorepo

Um repositório que guarda vários serviços, sites e bibliotecas de um mesmo produto. Cada parte
continua independente (é um [target](#target)), mas tudo fica perto: código, testes, contratos,
infraestrutura e documentação.

## Nível

O grau de rigor da segurança: `wood`, `bronze`, `silver` ou `gold`. Como faixas de arte
marcial, cada nível exige tudo do anterior e mais alguns [gates](#gate). Veja
[níveis e gates](niveis-e-gates.md).

## Onda

Um grupo de targets do [plano](#plano) que não dependem um do outro e podem rodar ao mesmo
tempo. As ondas seguem a ordem das dependências: primeiro as bibliotecas, depois quem as usa. No
relatório e no portal o campo se chama `waves`.

## OPA e Rego

O **OPA** (Open Policy Agent) é uma ferramenta aberta que avalia regras; **Rego** é a linguagem
dessas regras. As checagens da [política da organização](#politica-da-organizacao) são escritas em
Rego no repositório `hermes-politicas`, fora do Hermes. Por isso qualquer ferramenta, ou você no
terminal, avalia as mesmas regras com `opa eval`. Veja a
[ADR 0023](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0023-politicas-da-org.md).

## Overlay

A pasta de um ambiente dentro do [Kustomize](#kustomize):
`infra/kubernetes/kustomize/<ID>/overlays/<ambiente>/`. O arquivo `kustomization.yaml` dali diz
qual [digest](#digest) roda naquele ambiente. Promover é mudar esse arquivo por PR.

## Owner (da org)

O papel mais alto numa org do GitHub, o de administrador: pode mudar configurações da org,
criar secrets e variables da org e rulesets nos repositórios. O `hermes setup org` precisa de um
owner. Quem não é owner pede ao time da plataforma para incluir o repositório em
`governanca.repositorios` e rodar o setup (veja [repositório governado](#repositorio-governado)).

## Pedido de repositório

A issue `hermes: criar <nome>` que o portal abre no `.github` da org quando alguém usa
"Criar monorepo" ou "Criar single repo". O Hermes publica o plano na issue, um
[administrador do Hermes](#administrador-do-hermes) que não seja quem pediu aceita com `/aprovar`, e o
`hermes novo` cria o repositório. Desde a v0.43.0. Veja
[Criar um repositório](../guias/criar-repositorio.md).

## Piso

O mínimo de [nível](#nivel) e [modo](#modo-observe-warn-block) que a org exige, definido no
`hermes-org.yml`. O repositório pode pedir mais rigor, nunca menos. Pedir menos gera `POL001`, e
o piso vale mesmo assim.

## Plano

A lista do que uma execução vai rodar: quais targets, em que ordem ([ondas](#onda)) e por quê
(o que mudou). O mesmo commit sempre gera o mesmo plano. Rode `hermes plan` para ver.

## Política da organização

As regras de uso do GitHub da org: nomes de repositórios e times, permissões, proteção de branch,
segurança e ciclo de vida. Ficam no [catálogo de políticas](#catalogo-de-politicas-catalogoyml) e
são conferidas pelo `hermes politicas auditar`, que só lê a org e grava a
[conformidade](#conformidade-conformidadejson). Aplicar as regras na org é com Terraform, regra a
regra, depois de auditadas. Não confundir com o [piso](#piso) do `hermes-org.yml`. Veja
[Auditar as políticas da organização](../guias/politicas-da-org.md).

## Pós-mortem

O documento que o time escreve depois de um [hotfix](#hotfix): o que aconteceu, por quê e como
evitar. O Hermes não escreve o pós-mortem, só cobra o link: um PR que preenche `posmortem_url`
no registro `.hermes/hotfix/<N>.yml` até o prazo (`posmortem_horas`). Vencido, nenhum hotfix novo
entra (`HOT005`).

No [quebra-vidro](../guias/quebra-vidro.md), cada commit que entrou sem PR abre uma issue de
pós-mortem (a etiqueta da issue, no engine, se chama "pós-morte").

## Promoção

Levar um [digest](#digest) de um ambiente para o seguinte (de dev para homolog, por exemplo). É
sempre um PR que muda o [overlay](#overlay), aberto pelo próprio Hermes. Ambiente `automatico`
recebe merge automático; produção exige aprovação. Veja
[promoção por PR](../explicacao/promocao-por-pr.md).

## Pull request (PR)

O pedido para juntar sua branch na `main`. É onde o Hermes CI roda e onde outra pessoa revisa.
No Hermes, toda mudança entra por PR, inclusive as de ambiente.

## Pull secret

A credencial que o Kubernetes usa para baixar uma [imagem](#imagem) de um
[registry](#registry) privado. No [GHCR](#ghcr), toda imagem nova nasce privada, então o
cluster precisa de um pull secret com um token de leitura de pacotes. Veja
[o cluster local](../guias/cluster-local.md).

## Quarentena

O estado do [digest](#digest) que um [rollback](#rollback) tirou de um ambiente: não volta para lá, nem
entra no ambiente seguinte, sem liberação (`QUA001`). Como um lote recolhido da prateleira. Sai do
histórico do Git; `hermes quarentena` mostra a lista. Desde a v0.33.0. Veja
[Liberar um digest em quarentena](../guias/liberar-quarentena.md).

## Quatro olhos

Quem participou da mudança não é quem a aprova. Não conta a aprovação de quem pediu a promoção, empurrou
commit no PR ou escreveu o código entregue. A org escolhe o rigor em `governanca.quatro_olhos` (padrão
`estrito`). Desde a v0.33.0. Veja [Aprovar uma produção](../guias/aprovar-producao.md#quatro-olhos-quem-conta).

## rc

*Release candidate*, ou candidata a versão. O rótulo `vX.Y.Z-rc.N` (ou só `rc.N`, num target sem
versão) é colocado nas imagens da [candidata](#candidata) N. É só um rótulo para pessoas: o deploy continua por digest.

## Registry

O "depósito" onde as [imagens](#imagem) ficam guardadas, como o [GHCR](#ghcr). O endereço vem do
`hermes-org.yml` (por exemplo, `ghcr.io/acme`).

## Relatório (hermes-report.json)

O arquivo que toda execução gera com tudo o que aconteceu: plano, gates, achados, versões. O
resumo do job, o portal e a CLI leem dele. Fica no artefato `hermes-report` da execução. Veja [hermes-report.json](hermes-report.md).

## Release

A página no GitHub com as notas de uma versão (`loja-api v1.5.0`), agrupadas em quebras,
novidades e correções. É o CHANGELOG do target: não existe arquivo `CHANGELOG.md` para editar.

## Render

O resultado do `kustomize build`: o que o cluster recebe de verdade, com [overlay](#overlay), base, patches
e componentes juntos. Desde a v0.33.0, o Hermes compara o render de produção antes e depois do PR: se
muda, é mudança de produção (`PRD001`), venha de que arquivo vier.

## Repositório governado

Um repositório que está em `governanca.repositorios` do [hermes-org.yml](#hermes-orgyml) e em
que o `hermes setup org --apply` já rodou. Só nele o Hermes funciona completo: o
[ruleset](#ruleset) torna o `Hermes CI` obrigatório, o merge é só [squash](#squash) com o
título do PR, o auto-merge está ligado (o PR de dev entra sozinho) e os
[environments](#environment-github-environment) existem. Confira em **Settings** do
repositório; o `hermes doctor` não enxerga essas configurações.

## Retomada

O Hermes levar, no push seguinte, um target que ainda não chegou ao primeiro ambiente: o push anterior
falhou, foi cancelado ou a promoção espera o merge. O relatório marca `resumed: true`. Desde a v0.33.0.

## Rollback

Voltar um ambiente para o último digest não rejeitado (ou para um que você escolhe, entre os que ele já
usou). O digest que sai fica em [quarentena](#quarentena). Também é um PR: o Hermes abre sozinho quando o
[smoke](#smoke) falha, ou você pede pelo workflow `hermes-rollback` (sem `target`, volta o que a
última promoção pôs no ambiente; `*`, todos). Em produção, ainda precisa
de aprovação. É a única mudança que passa num [ambiente congelado](#ambiente-congelado). Veja
[fazer rollback](../guias/rollback.md).

## Ruleset

O conjunto de proteções da `main` no GitHub, aplicado pelo Hermes com o nome `hermes-main`: PR
obrigatório, histórico linear, check `Hermes CI` obrigatório e nenhuma pessoa com bypass.

## SAST

Análise estática de segurança: lê o código procurando padrões perigosos, sem rodar a aplicação.
É o gate `sast` (regra `SAS001`).

## SBOM

*Software Bill of Materials*: a lista de ingredientes do software, com todas as dependências e
versões. É o gate `sbom` (regra `SBM001`).

## SCA

Análise das dependências de terceiros. No Hermes, o gate `sca` procura licenças proibidas ou
restritas (regra `SCA001`).

## SemVer

Versionamento semântico: `MAJOR.MINOR.PATCH`, como `1.5.0`. MAJOR sobe quando quebra
compatibilidade, MINOR quando há novidade, PATCH quando há correção. No Hermes, cada target tem
a sua versão, calculada a partir dos [Conventional Commits](#conventional-commits). Veja
[SemVer por target](../explicacao/semver-por-target.md).

## Smoke

Um teste rápido de "está vivo?" depois que uma promoção entra num ambiente com `smoke: true`: o
Hermes chama o endereço de saúde do serviço (por exemplo, `/health`). Se falhar, ele abre um
[rollback](#rollback) e não segue para o próximo ambiente. Desde a v0.34.0, só testa (e volta) os
targets que a promoção mudou. O nome vem da eletrônica: liga e vê
se sai fumaça.

## Squash

Juntar todos os commits de um PR num só na hora do merge. A `main` fica com um commit por PR. O
**título do PR** vira a primeira linha desse commit (por isso o `CMT001` confere o título) e,
desde a v0.23.0, a **descrição do PR** vira o corpo: é ali que vão os rodapés `Versao:` e
`BREAKING CHANGE:`. Os commits intermediários da branch não entram. O `hermes setup org` deixa só
o squash ligado nos repositórios governados, com essa configuração (`PR_TITLE` e `PR_BODY`).

## Stack

A tecnologia de um target. O Hermes suporta .NET (`*.sln`, `*.csproj`), Java (`pom.xml`,
`build.gradle`) e Angular (`angular.json`). O arquivo da stack é o que faz uma pasta virar
[target](#target).

## Tag

Um rótulo com nome. Numa imagem (`v1.5.0`, `v1.5.0-rc.3`), é um apelido para um digest. No Git
(`loja-api/v1.5.0`), marca o commit de uma versão. No Hermes, o deploy nunca usa tag. A tag
`vX.Y.Z-rc.N` da imagem pode mudar de imagem enquanto a candidata não entrou (uma
candidata substituta reaproveita o número); as outras não mudam. Veja [tags de imagem e Git](tags.md).

## Target

Cada parte do monorepo que pode ser construída, testada ou implantada sozinha: um serviço, um
site, um worker, uma biblioteca. O Hermes descobre os targets pelo arquivo da
[stack](#stack), sem lista manual. Cada um tem um [ID](#id-do-target) único, usado na imagem,
nos overlays, nos checks e nas tags.

## TechDocs

A documentação de um serviço escrita em Markdown, com um `mkdocs.yml`, que o Backstage
publica como site. Fica na pasta do target (`docs/` e `mkdocs.yml`). Fica fora do
[hash de conteúdo](#hash-de-conteudo): mudar só a documentação não gera imagem nem versão nova.
Vale para o target na raiz desde a v0.20.5 e para qualquer target desde a v0.23.0 (só no topo da
pasta do target; um `docs/` dentro de `src/` conta).

## Trunk-based

Um jeito de trabalhar em que só existe uma branch principal (a `main`, o "tronco"). Todo mundo
trabalha em branches curtas e PRs pequenos que voltam rápido para ela. Não existem branches
`develop` ou `homolog`. Desde a v0.41.0, o Hermes cobra a branch curta (`TBD001`), o PR pequeno
(`TBD002`) e a `main` vermelha só aceitando correção (`TBD003`). Veja
[os padrões](../comece-aqui/padroes.md#as-quatro-promessas-e-quem-cobra-cada-uma).

## UAT

*User Acceptance Testing*, ou teste de aceitação do usuário. No Hermes, é o
[aceite](#aceite-uat) da candidata antes da produção.

## Versão já liberada

Quando a versão que um target leva para produção já tem tag Git e Release em outro commit. Desde a
v0.40.0, o Hermes compara o conteúdo do target nos dois commits. Se é o **mesmo** (a imagem só foi
reconstruída), a versão continua a mesma, sem tag nem Release novos. Se é **outro**, a candidata e
o PR de produção avisam com o `REL003`, e na liberação o target recebe a **próxima versão livre**.
Veja
[SemVer por target](../explicacao/semver-por-target.md#a-versao-ja-existe-o-aviso-rel003).

## Waiver

Uma exceção escrita e temporária a um gate, com dono, justificativa e data de validade, em
`.hermes/waivers.yml`. Entra num PR próprio e não pode passar do limite de dias da org. Segredos
e vulnerabilidades CRITICAL nunca podem ser dispensados. Veja [pedir um waiver](../guias/waivers.md).

## Wave

O nome em inglês de [onda](#onda). Aparece só no campo `waves` do relatório.

## Webhook

Um endereço secreto que recebe mensagens. O Hermes manda os avisos do Teams para o webhook de cada
canal. Quem tem o endereço consegue postar no canal: por isso ele fica em secret, nunca em YAML.

## Workflow reutilizável

Um workflow do GitHub Actions que mora no engine e é chamado pelo [caller](#caller) de cada
repositório. Assim a lógica de CI/CD fica num lugar só e todo repositório roda igual.
