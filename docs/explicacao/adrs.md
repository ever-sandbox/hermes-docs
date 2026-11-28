# Decisões (ADRs)

As decisões de arquitetura do Hermes ficam no engine, em
[`docs/adr/`](https://github.com/ever-sandbox/hermes-engine/tree/main/docs/adr), no formato curto
**Contexto, Decisão, Consequências**. Um ADR aceito não é editado: é substituído por outro. Abaixo,
o resumo de cada um.

| # | Decisão | Em uma frase |
|---|---|---|
| [0001](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0001-orquestrador-fino.md) | Orquestrador fino, lógica no engine | O Actions só dispara; cada `run:` é uma chamada ao `hermes` e toda decisão é Python testável |
| [0002](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0002-contratos-unicos.md) | Contratos únicos gerados dos modelos | Um contrato por propósito; JSON Schemas gerados dos modelos e conferidos no CI |
| [0003](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0003-governanca-da-base.md) | Governança lida da branch base | Em PRs, config, waivers e política vêm da base; o PR não afrouxa o próprio gate |
| [0004](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0004-so-endurece.md) | Política "só endurece" entre org e repo | Vale o mais rígido entre o piso da org e o repo; pedir menos gera `POL001` |
| [0005](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0005-sem-org-fixa.md) | Nenhum nome de org no código | Tudo que é da org mora no `hermes-org.yml`; um guard reprova termos proibidos |
| [0006](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0006-status-hermes-ci.md) | `Hermes CI` como commit status | Um nome fixo de check em todo repo, publicado sempre; job pulado não aprova |
| [0007](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0007-promocao-por-pr.md) | Promoção por PR de digest | Ambiente = ponteiro de digest no overlay; cada promoção é um PR com o mesmo digest |
| [0008](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0008-modo-desenvolvimento.md) | Modo desenvolvimento | Autoaprovação temporária (máx. 90 dias) pela etiqueta `hermes:aprovado`, visível como `DEV001` |
| [0009](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0009-ids-do-padrao-de-monorepo.md) | IDs pelo padrão de monorepo | `<target>`, `<bc>-<sub>`, `<lib>`; a `.sln` define o target .NET |
| [0010](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0010-smoke-e-rollback.md) | Smoke e rollback por PR | Smoke depois da promoção; falhou, abre rollback e para a cadeia |
| [0011](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0011-assinatura-de-imagens.md) | Assinatura keyless | cosign com OIDC do Actions no build; `cosign verify` em todo PR de overlay |
| [0012](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0012-candidata-e-aceite.md) | Candidata e aceite (UAT) | Conjunto congelado e aceito antes da produção; `ACE001`, `REL001`, `REL002` |
| [0013](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0013-semver-por-target.md) | SemVer por target | Versão dos Conventional Commits; liberação com tag Git, tag de imagem e Release |
| [0014](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0014-cache-por-conteudo.md) | Cache por conteúdo | Imagem reaproveitada pelo hash do conteúdo do target; config não reconstrói |
| [0015](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0015-imagem-com-id-do-target.md) | Imagem com o ID do target | A imagem é `<registry>/<alvo>`, sem o produto (v0.20.0) |

Para propor uma decisão nova, abra um PR no engine com o ADR seguinte da numeração.
