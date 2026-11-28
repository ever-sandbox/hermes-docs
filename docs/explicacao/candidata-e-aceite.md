# Candidata e aceite

## O problema

Promover direto de homolog para produção levava um conjunto que podia mudar até o merge. E não
havia registro de quem aceitou o quê.

## A decisão

Antes da produção, o conjunto é **congelado** (candidata) e **aceito** (UAT) por pessoas
autorizadas. Só então a produção recebe o PR.

```
homolog mergeado + smoke ok
        │
        ▼
PR "candidata N"  ── infra/releases/candidata-N.yaml (só digests ≠ prod)
        │             etiquetas rc.N e vX.Y.Z-rc.N nas imagens
        │  ACE001: APPROVED de quem está em `aceite` (ou `aprovadores`); autor não conta
        ▼
merge = aceite
        │
        ▼
PR "promover prod com a candidata N"
        │  overlays nos digests do manifesto
        │  infra/releases/aceite-candidata-N.yaml (hash do manifesto, PR, quem aceitou)
        │  hermes-origem.yaml com candidata: N
        │  PRD001: APPROVED de um aprovador; autor não conta
        ▼
merge = produção + liberação
```

### Candidata

- Contém só os digests que diferem de prod, com a versão de cada target.
- A numeração é sequencial.
- Uma candidata nova substitui a anterior ainda aberta: a anterior é fechada com o comentário
  "Candidata substituída pela candidata N por #PR." e a etiqueta `hermes:substituido`. Candidata
  fechada **sem** essa etiqueta foi reprovada.
- As etiquetas `rc.N` e `vX.Y.Z-rc.N` são só rótulos no registry (o deploy segue por digest). Antes
  do merge, uma candidata que substitui a anterior reaproveita o número e move a etiqueta; depois
  do merge, o número nunca volta a ser usado.

### Aceite

Fechar o PR da candidata é reprovar. Aprovar e mergear é aceitar.

### Anti-bypass

- `REL002`: todo digest novo num overlay de produção precisa estar numa candidata aceita. O CI
  confere o hash do manifesto da base e reconfere o aceite na API (PR mergeado, contendo o
  manifesto e com aprovação válida).
- `REL001`: o que já está em `infra/releases/` não muda nem some.

## Consequências

- São dois PRs humanos até produção (aceite e aprovação), ambos com trilha no Git.
- Um rollback em produção só volta para um digest que já esteve numa candidata aceita.
- O portal mostra cada candidata com estado (aguardando aceite, aceita, em prod, liberada,
  substituída, reprovada) e quem aceitou.

ADR: [0012](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0012-candidata-e-aceite.md).
