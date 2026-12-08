# Glossário

**Bounded context.** Pasta em `apps/` que só agrupa targets do mesmo assunto, como `catalogo/`.
Não é um target.

**Candidata.** O pacote de imagens que vai para produção, congelado num arquivo. O QA aceita a
candidata antes de alguém aprovar produção.

**Caminho até produção.** O comentário que o Hermes mantém no seu PR depois do merge. Mostra em
que etapa a mudança está (`código ✅ → dev ✅ → homolog ⏳ → candidata ○ → prod ○`) e quem precisa
agir. Veja [Do merge à produção](ate-producao.md#onde-esta-a-minha-mudanca).

**Digest.** A impressão digital de uma imagem (`sha256:...`). Os ambientes apontam sempre para o
digest, nunca para uma etiqueta.

**Gate.** Uma verificação que o código precisa passar: testes, segredos, vulnerabilidades. Veja
[Gates](gates.md).

**Hash de conteúdo.** A soma dos arquivos de um target e das bibliotecas dele. Mesmo hash, mesma
imagem: o Hermes não constrói de novo.

**Hermes CI.** O único check obrigatório dos PRs. Verde é condição para o merge.

**ID do target.** O nome do target em todo lugar: pasta, imagem, Kubernetes, título do PR e tag.

**Nível.** Quais gates rodam no repositório: `wood`, `bronze`, `silver` ou `gold`.

**Modo.** Se os gates do nível bloqueiam (`block`), avisam (`warn`) ou só informam (`observe`).

**Monorepo de produto.** Um repositório com todas as partes de um produto.

**Onda.** Um grupo de targets que roda junto. Quem depende de outro roda numa onda depois.

**Overlay.** O arquivo de `infra/kubernetes/kustomize/<ID>/overlays/<ambiente>/` com o digest que
roda naquele ambiente. Quem escreve é o Hermes, pelos PRs de promoção.

**Promoção.** Levar uma imagem de um ambiente para o próximo, por um PR.

**Reconstrução.** Uma imagem construída de novo com o **mesmo conteúdo** (imagem base nova, cache
perdido). Fica com a mesma versão, sem tag nem Release novos. Até a v0.38, ganhava a tag
`vX.Y.Z+build.N`; o Hermes não cria mais essa tag.

**Release.** A página da versão no GitHub, com as notas, criada quando a versão chega a produção.

**Rollback.** Voltar um ambiente para a imagem anterior, por um PR.

**Smoke.** Uma chamada de saúde no serviço logo depois de cada promoção.

**Target.** Uma parte do monorepo que pode ser construída, testada e implantada sozinha. Veja
[Seu monorepo](monorepo.md).

**Waiver.** Uma exceção escrita a um gate, com dono e prazo, em `.hermes/waivers.yml`.
