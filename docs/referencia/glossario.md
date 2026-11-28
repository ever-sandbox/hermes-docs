# Glossário

## Aceite (UAT)
Aprovação do PR da candidata por quem está em `aceite` do ambiente de produção (ou `aprovadores`,
se vazio). O autor não conta. Exigido pela regra `ACE001`.

## Alvo
Sinônimo de [target](#target) nos contratos em português (`alvos`, `<alvo>`).

## Ambiente
Um elo da cadeia de promoção (`ciclo.ambientes` do `hermes.yml`). No Git, é o overlay
`infra/kubernetes/kustomize/<alvo>/overlays/<ambiente>/`.

## Base (branch base)
A branch para onde o PR vai. O Hermes lê a governança dela, não do PR.

## Bounded context (bc)
Agrupamento de subtargets em `apps/<categoria>/<bc>/<sub>/`. O ID do subtarget é `<bc>-<sub>`.

## Caller
O workflow fino do repositório (`.github/workflows/hermes.yml`) que só chama o workflow
reutilizável do engine.

## Candidata
Manifesto imutável `infra/releases/candidata-<N>.yaml` com os digests que vão para produção. Cada
imagem ganha as etiquetas `rc.N` e `vX.Y.Z-rc.N`.

## Digest
Identificador imutável de uma imagem (`sha256:…`). Todo ambiente aponta para um digest, nunca para
uma tag.

## Engine
O `hermes-engine`: CLI, contratos, regras e workflows reutilizáveis. Toda decisão mora nele.

## Gate
Uma verificação com nome agnóstico de ferramenta (`compliance`, `secrets`, `sast`, `test`, ...).
Veja [níveis e gates](niveis-e-gates.md).

## Hermes CI
O único required check. Commit status publicado pelo engine no fim de toda execução.

## Liberação
O que acontece no merge do PR de produção: tag Git `<alvo>/vX.Y.Z`, tag `vX.Y.Z` na imagem e GitHub
Release.

## Modo desenvolvimento
Exceção temporária da org (máx. 90 dias) em que a etiqueta `hermes:aprovado` conta como aprovação,
inclusive do autor.

## Nível
`wood`, `bronze`, `silver` ou `gold`: quais gates rodam e bloqueiam.

## Piso
O mínimo exigido pela org no `hermes-org.yml`. O repositório pode subir, nunca descer.

## Plano
Quais targets uma execução seleciona, em que ordem (waves) e por quê. É determinístico e tem um
`hash`.

## Promoção
PR que copia o digest de um ambiente para o seguinte.

## Smoke
Health check HTTP depois que uma promoção entra num ambiente com `smoke: true`.

## Target
Unidade construível descoberta pelos arquivos da stack: `apps/<categoria>/<target>/` (ID
`<target>`), `apps/<categoria>/<bc>/<sub>/` (ID `<bc>-<sub>`), `shared/libraries/<lib>/` (ID
`<lib>`), a raiz do repositório (ID `root`) ou outro caminho (ID = caminho com `-`). O ID é usado
na imagem, nos overlays, nos checks e nas tags.

## Waiver
Exceção temporária a uma regra, com dono, justificativa e validade, em `.hermes/waivers.yml`.

## Wave
Grupo de targets sem dependência entre si, que pode rodar em paralelo. As waves seguem a ordem das
dependências.
