# Glossário

As palavras do dia a dia, em uma ou duas frases. Cada uma leva ao
[glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/), que tem também os
[termos oficiais](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#termos-oficiais) do Hermes.

**Bounded context.** Pasta em `apps/` que só agrupa targets do mesmo assunto, como `catalogo/`.
Não é um target. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#bounded-context-bc).

**Candidata.** O pacote de imagens que vai para produção, congelado num arquivo. O QA aceita a
candidata antes de alguém aprovar produção. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#candidata).

**Caminho até produção.** O comentário que o Hermes mantém no seu PR depois do merge. Mostra em
que etapa a mudança está (`código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○`) e quem precisa
agir. Veja [Do merge à produção](ate-producao.md#onde-esta-a-minha-mudanca). [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#caminho-ate-producao).

**Digest.** A impressão digital de uma imagem (`sha256:...`). Os ambientes apontam sempre para o
digest, nunca para uma etiqueta. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#digest).

**Gate.** Uma verificação que o código precisa passar: testes, segredos, vulnerabilidades. Veja
[Gates](gates.md). [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#gate).

**Hash de conteúdo.** A soma dos arquivos de um target e das bibliotecas dele. Mesmo hash, mesma
imagem: o Hermes não constrói de novo. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#hash-de-conteudo).

**Hermes CI.** O único check obrigatório dos PRs. Verde é condição para o merge. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#hermes-ci).

**ID do target.** O nome do target em todo lugar: pasta, imagem, Kubernetes, título do PR e tag. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#id-do-target).

**Nível.** Quais gates rodam no repositório: `wood`, `bronze`, `silver` ou `gold`. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#nivel).

**Modo.** Se os gates do nível bloqueiam (`block`), avisam (`warn`) ou só informam (`observe`). [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#modo-observe-warn-block).

**Monorepo de produto.** Um repositório com todas as partes de um produto. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#monorepo).

**Onda.** Um grupo de targets que roda junto. Quem depende de outro roda numa onda depois. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#onda).

**Etapa.** Cada passo do caminho até produção: código, dev, homolog, candidata e prod, um PR cada. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#etapa).

**Overlay.** O arquivo de `infra/kubernetes/kustomize/<ID>/overlays/<ambiente>/` com o digest que
roda naquele ambiente. Quem escreve é o Hermes, pelos PRs de promoção. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#overlay).

**Promoção.** Levar uma imagem de um ambiente para o próximo, por um PR. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#promocao).

**Reconstrução.** Uma imagem construída de novo com o **mesmo conteúdo** (imagem base nova, cache
perdido). Fica com a mesma versão, sem tag nem Release novos. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#versao-ja-liberada).

**Release.** A página da versão no GitHub, com as notas, criada quando a versão chega a produção. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#release).

**Rollback.** Voltar um ambiente para a imagem anterior, por um PR. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#rollback).

**Smoke.** Uma chamada de saúde no target logo depois de cada promoção. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#smoke).

**Target.** Uma parte do monorepo que pode ser construída, testada e implantada sozinha. Veja
[Seu monorepo](monorepo.md). [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#target).

**Waiver.** Uma exceção escrita a um gate, com dono e prazo, em `.hermes/waivers.yml`. [No glossário completo](https://ever-sandbox.github.io/hermes-docs/referencia/glossario/#waiver).
