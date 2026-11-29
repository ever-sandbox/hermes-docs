# Cache por conteúdo

## O problema

Mudar a versão do engine ou o `hermes.yml` seleciona todos os targets, porque um caminho fora de
target conta para todos. Se cada build publicasse uma imagem nova, o digest mudaria sem mudança de
código, a promoção levaria esse rebuild até produção com a mesma versão, e a tag `<alvo>/vX.Y.Z`
já existente impediria a liberação.

## A decisão

**Hash de conteúdo.** O plano calcula, para cada target, o sha256 dos pares (caminho, blob do git)
do target e das suas dependências internas. Para o target na raiz, ficam de fora `infra/`,
`.github/`, `.hermes/`, `hermes.yml` e a documentação (`docs/`, `mkdocs.yml`,
`catalog-info.yaml`, desde a v0.20.5). O valor vai em `plan.targets[].content_hash`.

**Reaproveitamento.** No push da `main`:

- se o registry já tem `<imagem>:hash-<40>`, o Hermes usa esse digest **sem build**;
- senão, constrói e publica com essa etiqueta.

A imagem também recebe `sha-<commit>` e `X.Y.Z-build.N.sha7`. O resultado aparece em
`plan.targets[].cache`: `reused` ou `executed`.

**Promoção.** O PR de dev leva só os digests que diferem dos que já estão em dev. Sem nenhum
diferente, não abre PR.

## Consequências

- Uma mudança só de configuração não reconstrói nem promove nada.
- O build depende do `Dockerfile` do target e do que ele copia. Um `Dockerfile` que copia algo fora
  do target e das dependências fica fora do hash. O padrão de monorepo não faz isso.
- Testes e scans continuam rodando para os targets selecionados. Só a imagem vem do cache.

## Seleção × cache

São duas perguntas diferentes:

| Pergunta | Quem responde | Onde ver |
|---|---|---|
| Este target precisa ser verificado neste PR? | O plano (classificação dos arquivos alterados) | `plan.targets[].selected` e `reasons` (`--why`) |
| A imagem deste conteúdo já existe? | O hash de conteúdo | `plan.targets[].cache` |

ADR: [0014](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0014-cache-por-conteudo.md).
