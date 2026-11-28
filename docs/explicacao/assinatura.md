# Assinatura das imagens

## O problema

A promoção copia digests entre overlays. Sem assinatura, qualquer digest colado num PR, inclusive
de uma imagem construída fora do Hermes, poderia chegar a um ambiente.

## A decisão: cosign keyless

**Assinar.** Em push confiável, depois de publicar cada imagem, o workflow reutilizável do engine
roda `cosign sign` em modo *keyless*, com o OIDC do GitHub Actions (`id-token: write`). Não há chave
para guardar ou rotacionar: a identidade é o próprio workflow. A anotação
`hermes.repo=<owner>/<repo>` registra qual repositório construiu a imagem.

**Verificar.** Todo PR que muda um overlay tem cada digest verificado com `cosign verify`, exigindo:

- certificado emitido para o workflow `<engine>/.github/workflows/ci.yml` numa tag `hermes/v*`;
- emissor `https://token.actions.githubusercontent.com`;
- repositório do workflow e anotação iguais ao repositório do PR.

O repositório do engine vem de `engine.repo` do `hermes-org.yml`.

## O gate `signature`

| Regra | Quando | Com o gate bloqueante (silver, gold) |
|---|---|---|
| `SIG001` | A assinatura falhou no build | A imagem não vira artefato e não é promovida |
| `SIG002` | A verificação falhou na promoção | O PR é reprovado |

Em `wood` e `bronze` o gate não roda. O campo `artifacts[].signed` do relatório e `assinada` no
`hermes-origem.yaml` mostram se cada imagem foi assinada.

## Consequências

- O caller precisa de `permissions: id-token: write`. O `hermes doctor` acusa a falta.
- Digests anteriores à assinatura não passam mais na promoção em silver e gold: promova a partir
  de um build novo.
- As assinaturas vão para o log público de transparência do Sigstore (Rekor), com o nome da
  imagem. Em repositórios privados, avalie um Sigstore privado antes de ligar.
- Próximo passo previsto: Kyverno `verifyImages` no cluster, com a mesma identidade.

ADR: [0011](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0011-assinatura-de-imagens.md).
