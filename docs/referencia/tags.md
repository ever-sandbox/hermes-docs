# Tags de imagem e Git

O deploy é **sempre por digest**. As tags são rótulos para pessoas e para o cache, e o mesmo
digest atravessa todos os ambientes. Só `vX.Y.Z-rc.N` (ou `rc.N`, em target sem versão) pode ser regravada em outra imagem, e só
antes do merge da candidata (veja a tabela).

## Nome da imagem

`<registry>/<repositório>/<alvo>`, por exemplo `ghcr.io/acme/loja/loja-api`. O `registry` vem
do `hermes-org.yml` (ou da variable `HERMES_REGISTRY`), `<repositório>` é o nome do repositório
no GitHub, em minúsculas, e `<alvo>` é o ID do target. A imagem de migração de banco é
`<registry>/<repositório>/<alvo>-banco`.

!!! note "Mudança na v0.44.0"
    Até a v0.43, a imagem era `<registry>/<alvo>`, um nome para a org inteira: dois repositórios
    com o mesmo ID disputavam o mesmo pacote. Repositórios que já estão implantados não precisam
    de PR: a próxima promoção mantém no overlay o nome que a base usa (`name`) e grava a imagem
    nova em `newName`, junto com o digest:

    ```yaml
    images:
      - name: ghcr.io/acme/loja-api          # o nome da base, de antes da v0.44
        newName: ghcr.io/acme/loja/loja-api  # a imagem que roda
        digest: sha256:...
    ```

    Para tirar o `newName` (opcional), troque no mesmo PR o `image:` da base, o `imagem:` do
    `banco.yaml` e o `name` das entradas dos overlays pelo nome novo. No GHCR cada imagem é um
    pacote: o primeiro build depois da atualização cria `loja/loja-api` (e constrói de novo, sem
    cache), e quem puxa a imagem no cluster precisa de leitura nesse pacote novo. Veja o
    [ADR 0039]({hermes_github}/hermes-engine/blob/main/docs/adr/0039-imagem-por-repositorio.md).

!!! note "Mudança na v0.20.0"
    Até a v0.19, a imagem era `<registry>/<produto>-<alvo>`. A promoção substitui a entrada antiga
    do mesmo target no overlay, e o rollback volta o nome que a imagem tinha na época. A base do
    Kustomize dos repositórios existentes precisa apontar para o nome novo. Veja o
    [ADR 0015]({hermes_github}/hermes-engine/blob/main/docs/adr/0015-imagem-com-id-do-target.md).

## Tags de imagem

Desde a v0.40.0, uma pessoa só precisa olhar duas etiquetas: `vX.Y.Z-rc.N` (a candidata) e
`vX.Y.Z` (a versão liberada). As outras duas são internas: o Hermes as usa para rastrear o commit
e para o cache.

| Tag | Exemplo | Quando é gravada | Para quê |
|---|---|---|---|
| `vX.Y.Z-rc.N` | `v0.2.0-rc.3` | Abertura do PR da candidata N | **Para pessoas.** Versão + candidata. Antes do merge pode ser regravada por uma candidata substituta com o mesmo N e a mesma versão; depois, nunca |
| `vX.Y.Z` | `v0.2.0` | Liberação, depois do merge do PR de produção | **Para pessoas.** Versão liberada em produção |
| `sha-<12>` | `sha-96783b6f3e17` | Build na `main` | Interna. Commit que gerou (ou reaproveitou) a imagem; 12 primeiros caracteres |
| `hash-<40>` | `hash-3f2a9c…` | Build na `main` | Interna. Cache por conteúdo (40 primeiros hex do hash de conteúdo do target): se já existe **e há prova de que a `main` a construiu** (desde a v0.33.0), o build reaproveita o digest sem reconstruir |
| `rc.N` | `rc.3` | Abertura do PR da candidata N | Só para target **sem versão**. Faz o papel de `vX.Y.Z-rc.N` |

As tags `vX.Y.Z-rc.N`, `rc.N` e `vX.Y.Z` são gravadas com `crane tag` no mesmo digest: nada é
baixado nem reconstruído. Uma falha ao etiquetar aparece nas ações do relatório e não desfaz a
candidata nem a liberação.

!!! note "Etiquetas que saíram na v0.40.0"
    Até a v0.38, a imagem também ganhava `X.Y.Z-build.<execução>.<sha7>` no build, `rc.N` em
    todo target com versão e `vX.Y.Z_build.N` numa reconstrução. O Hermes não cria mais essas
    etiquetas. As que já existem continuam no registry. Se um script seu usa alguma delas, troque
    pelo digest, por `sha-<12>` ou por `vX.Y.Z-rc.N`. Veja o
    [ADR 0033]({hermes_github}/hermes-engine/blob/main/docs/adr/0033-versao-e-conteudo.md).

## Tags Git e Releases

| Item | Formato | Quando |
|---|---|---|
| Tag Git (monorepo) | `<alvo>/vX.Y.Z` | Liberação, depois do merge do PR de produção, no commit do build. É a única tag Git que o Hermes cria: `vX.Y.Z-rc.N` existe só no registry |
| Tag Git (target na raiz) | `vX.Y.Z` | Idem |
| GitHub Release | título `<alvo> vX.Y.Z` | Idem, com as notas desde a versão anterior (quebras, novidades, correções) |

- A versão parte da última tag **estável** do target. Pré-releases e as tags antigas
  `+build.N` não contam.
- **Uma versão é um conteúdo só** (desde a v0.40.0). Se a tag já existe em outro commit, o
  Hermes compara o conteúdo do target nos dois commits:
    - **mesmo conteúdo** (a imagem só foi reconstruída, por exemplo com imagem base nova): nada
      de tag, etiqueta ou Release novos. A versão continua a mesma, e o digest novo fica no
      `hermes-origem.yaml` do ambiente;
    - **conteúdo diferente**: o target recebe a **próxima versão livre**, com tag, etiqueta e
      Release próprios. As notas dizem qual versão já era de outro conteúdo;
    - **sem como comparar** (o commit da tag não está no clone): vai sem tag nem Release, com um
      aviso `⚠` no log.
- A candidata e o PR de produção contam isso antes do merge, na caixa
  **"Versão já liberada (REL003)"**. Veja
  [REL003](../guias/diagnosticar-hermes-ci.md#rel003-a-versao-ja-foi-liberada).
- Reexecutar a liberação é seguro: a tag que já é do mesmo commit não é gravada de novo.
- O CHANGELOG são as notas dos Releases, não um arquivo no repositório.
- Até a v0.38, uma reconstrução ganhava a tag `<alvo>/vX.Y.Z+build.N` e um Release próprio.
  As que já existem ficam; o Hermes não cria mais.

## Tags do engine

O próprio engine é versionado com tags `hermes/vX.Y.Z` (e `hermes/vX.Y.Z-rc.N`). Repositórios e a
org sempre apontam para uma tag fixa; refs móveis não são aceitas pelos contratos. A assinatura das
imagens exige um certificado do workflow do engine numa tag `hermes/v*`.
