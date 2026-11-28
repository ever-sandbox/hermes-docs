# Hermes

O Hermes é uma plataforma de CI/CD para repositórios no GitHub. O GitHub Actions só dispara e
mostra o resultado. Quem decide o que roda, se passa e para onde promover é o **engine**, um CLI
em Python que roda igual no laptop e no CI. Testes, scans e builds rodam em contêineres via
Dagger.

Num repositório governado pelo Hermes:

- todo PR passa por um único check obrigatório, o **`Hermes CI`**;
- cada target é construído **uma vez** na `main`, e a imagem segue **por digest** de ambiente em
  ambiente;
- toda mudança de ambiente (promoção, candidata, produção, rollback) é **um PR** com trilha no
  Git;
- produção exige uma **candidata aceita** (UAT) e a **aprovação** de alguém que não é o autor;
- a liberação grava a versão SemVer do target (tag Git `<alvo>/vX.Y.Z`, tag da imagem e GitHub
  Release).

```
PR ─► Hermes CI (plano, gates, testes) ─► merge na main
main ─► build único ─► imagem por digest ─► PR promover dev (auto-merge)
dev ─► PR homolog ─► smoke ─► PR candidata (aceite/UAT) ─► PR prod (aprovação)
prod ─► liberação (tag <alvo>/vX.Y.Z, Release) │ falha ─► PR de rollback
```

## Por onde começar

A documentação segue o [Diátaxis](https://diataxis.fr/): cada seção responde a um tipo de
pergunta.

| Você quer... | Vá para |
|---|---|
| Aprender fazendo, do zero até produção | [Tutorial: do zero à produção](tutoriais/do-zero-ao-prod.md) |
| Resolver uma tarefa específica (aprovar, fazer rollback, pedir waiver...) | [Guias](guias/index.md) |
| Consultar um campo, comando, regra ou tag | [Referência](referencia/index.md) |
| Entender por que a plataforma funciona assim | [Explicação](explicacao/index.md) |

## Componentes

| Repositório | O que é |
|---|---|
| [`hermes-engine`](https://github.com/ever-sandbox/hermes-engine) | CLI `hermes`, contratos (JSON Schemas), regras, workflows reutilizáveis e templates |
| [`hermes-portal`](https://github.com/ever-sandbox/hermes-portal) | Portal somente leitura: relatórios, ambientes, candidatas e releases |
| `hermes-docs` (este) | Esta documentação |
| `<org>/.github` | Guarda o `hermes-org.yml`, a política da org |

!!! note "Exemplos fictícios"
    Os exemplos usam a org fictícia `acme`, o produto `loja` e o target `loja-api`.
    Troque pelos seus nomes.

!!! info "Versão"
    Esta documentação descreve o engine a partir da versão `hermes/v0.20.4`. Quando um
    comportamento depende de versão, o texto diz qual.
