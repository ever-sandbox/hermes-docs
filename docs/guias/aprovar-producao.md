# Aprovar uma produção

Chegar a produção exige dois PRs com decisão humana, cada um com uma regra própria:

| PR | Título | Regra | Quem decide |
|---|---|---|---|
| Candidata | `hermes: candidata <N> para <prod> (<sha7>)` | `ACE001` | Quem está em `aceite` do ambiente de produção (vazio: `aprovadores`) |
| Produção | `hermes: promover <prod> com a candidata <N> (<sha7>)` | `PRD001` | Quem está em `aprovadores` do ambiente de produção |

Nos dois, **o autor do PR não conta**. Os PRs são abertos pelo Hermes com o token de automação,
então qualquer pessoa da lista pode decidir.

## Aceitar a candidata (UAT)

1. Abra o PR da candidata. O arquivo `infra/releases/candidata-<N>.yaml` lista os targets, os
   digests e as versões que vão para produção. Só entram os digests que diferem de prod.
2. Valide esse conjunto no ambiente anterior à produção (normalmente homolog). As imagens também
   têm as etiquetas `rc.<N>` e `vX.Y.Z-rc.<N>` no registry, só como rótulo.
3. Se está bom, aprove o PR (**Review changes → Approve**). O `Hermes CI` é reavaliado sozinho
   no evento de revisão e fica verde. Faça o merge.
4. Se não está bom, **feche o PR**. Fechar sem merge é reprovar a candidata. A próxima mudança
   que chegar a homolog gera uma candidata nova.

Também pelo terminal:

```bash
gh pr review <número> --approve --body "Aceite: validado em homolog"
gh pr merge <número> --squash
```

## Aprovar a produção

O merge da candidata abre o PR de produção. Ele contém os overlays de prod nos digests do
manifesto, o registro `infra/releases/aceite-candidata-<N>.yaml` e o `hermes-origem.yaml` de cada
target com `candidata: <N>`.

1. Confira que os digests do PR são os da candidata aceita. O CI confere isso também
   (`REL002`): digest fora de uma candidata aceita reprova o PR.
2. Aprove o PR. O `PRD001` passa e o `Hermes CI` fica verde.
3. Faça o merge. O Argo CD (ou o seu mecanismo de deploy) aplica o overlay, e o Hermes faz a
   [liberação](../tutoriais/do-zero-ao-prod.md#11-liberacao): tag Git, tag `vX.Y.Z` na imagem e
   GitHub Release.

## Quem pode aprovar

Configure no ambiente de produção do `hermes.yml`:

```yaml
- nome: prod
  promove_de: homolog
  producao: true
  aprovadores: [acme*leads, maria-ops]   # usuários ou <org>*<time>
  aceite: [acme*qa]                      # quem aceita a candidata
```

!!! warning "Lista de aprovadores vazia"
    O schema descreve `aprovadores: []` como "herda os aprovadores padrão da org"
    (`aprovadores_padrao` do `hermes-org.yml`). Na versão atual do engine, a checagem do
    `PRD001` com a lista vazia aceita **qualquer revisor que não seja o autor**. Para restringir
    quem aprova produção, preencha `aprovadores` explicitamente.

Mudar `aprovadores` ou `aceite` é mudar governança: vale só depois do merge, porque o Hermes lê o
`hermes.yml` da branch base.

## Problemas comuns

| Sintoma | Causa | O que fazer |
|---|---|---|
| `ACE001` continua depois da aprovação | Quem aprovou não está em `aceite`/`aprovadores`, ou é o autor | Peça a revisão a alguém da lista |
| `PRD001` continua depois da aprovação | Idem, para `aprovadores` | Idem |
| `REL002` no PR de prod | Digest em prod que não está numa candidata aceita (PR editado à mão, por exemplo) | Não edite overlays de prod à mão; deixe o Hermes abrir o PR a partir da candidata |
| `REL001` | O PR altera ou apaga algo em `infra/releases/` | Esses arquivos são imutáveis. Reverta a mudança |
| Só uma pessoa no time | O GitHub não deixa o autor aprovar o próprio PR | Use o [modo desenvolvimento](modo-dev.md), temporário |
