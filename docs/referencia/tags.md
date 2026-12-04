# Tags de imagem e Git

O deploy é **sempre por digest**. As tags são rótulos para pessoas e para o cache, e o mesmo
digest atravessa todos os ambientes. Só `rc.N` e `vX.Y.Z-rc.N` podem ser regravadas em outra
imagem, e só antes do merge da candidata (veja a tabela).

## Nome da imagem

`<registry>/<alvo>`, por exemplo `ghcr.io/acme/loja-api`. O `registry` vem do `hermes-org.yml` e o
`<alvo>` é o ID do target.

!!! note "Mudança na v0.20.0"
    Até a v0.19, a imagem era `<registry>/<produto>-<alvo>`. A promoção substitui a entrada antiga
    do mesmo target no overlay, e o rollback volta o nome que a imagem tinha na época. A base do
    Kustomize dos repositórios existentes precisa apontar para o nome novo. Veja o
    [ADR 0015](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0015-imagem-com-id-do-target.md).

## Tags de imagem

| Tag | Exemplo | Quando é gravada | Para quê |
|---|---|---|---|
| `hash-<40>` | `hash-3f2a9c…` | Build na `main` | Cache por conteúdo (40 primeiros hex do hash de conteúdo do target): se já existe **e há prova de que a `main` a construiu** (desde a v0.33.0), o build reaproveita o digest sem reconstruir |
| `sha-<12>` | `sha-96783b6f3e17` | Build na `main` | Commit que gerou (ou reaproveitou) a imagem; 12 primeiros caracteres |
| `X.Y.Z-build.N.sha7` | `0.2.0-build.42.96783b6` | Build na `main` | Versão SemVer prevista + número da execução + commit. OCI não aceita o `+` do SemVer |
| `rc.N` | `rc.3` | Abertura do PR da candidata N | Rótulo da candidata. Antes do merge pode mudar de imagem se uma candidata substituir a anterior; depois, nunca |
| `vX.Y.Z-rc.N` | `v0.2.0-rc.3` | Abertura do PR da candidata N (target com versão) | Versão + candidata. Como `rc.N`, pode ser regravada por uma candidata substituta com o mesmo N e a mesma versão |
| `vX.Y.Z` | `v0.2.0` | Merge do PR de produção | Versão liberada em produção |

As tags `rc.N`, `vX.Y.Z-rc.N` e `vX.Y.Z` são gravadas com `crane tag` no mesmo digest: nada é
baixado nem reconstruído. Uma falha ao etiquetar aparece nas ações do relatório e não desfaz a
candidata nem a liberação.

## Tags Git e Releases

| Item | Formato | Quando |
|---|---|---|
| Tag Git (monorepo) | `<alvo>/vX.Y.Z` | Merge do PR de produção, no commit do build. É a única tag Git que o Hermes cria: `rc.N` e `vX.Y.Z-rc.N` existem só no registry |
| Tag Git (target na raiz) | `vX.Y.Z` | Idem |
| GitHub Release | título `<alvo> vX.Y.Z` | Idem, com as notas desde a versão anterior (quebras, novidades, correções) |

- A versão parte da última tag **estável** do target. Pré-releases não contam.
- Se a tag já existe em outro commit, o target é pulado sem gravar nada. Reexecutar é seguro.
  Desde a v0.36.0, a candidata e o PR de produção avisam isso antes do merge (`REL003`).
- O CHANGELOG são as notas dos Releases, não um arquivo no repositório.

## Tags do engine

O próprio engine é versionado com tags `hermes/vX.Y.Z` (e `hermes/vX.Y.Z-rc.N`). Repositórios e a
org sempre apontam para uma tag fixa; refs móveis não são aceitas pelos contratos. A assinatura das
imagens exige um certificado do workflow do engine numa tag `hermes/v*`.
