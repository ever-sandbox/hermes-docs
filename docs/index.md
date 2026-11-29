# Hermes

O Hermes leva o seu código do pull request até a produção. Você escreve o código e abre o PR.
O Hermes testa, constrói a imagem e prepara a entrega em cada ambiente. As pessoas certas só
entram para revisar e aprovar.

Você não precisa saber DevOps para usar o Hermes. Precisa saber três coisas:

1. **Tudo começa num PR.** Você abre, o Hermes testa.
2. **Só um check importa: o `Hermes CI`.** Verde, pode fazer o merge. Vermelho, ele diz o que
   corrigir.
3. **Toda entrega também é um PR.** O Hermes abre esses PRs sozinho. Você acompanha pelo GitHub.

## O caminho do código até a produção

```mermaid
flowchart LR
    A["Você abre o PR"] --> B{"Hermes CI<br/>verde?"}
    B -- "não" --> A
    B -- "sim" --> C["Merge na main"]
    C --> D["Hermes constrói<br/>a imagem uma vez"]
    D --> E["dev<br/>(automático)"]
    E --> F["homolog"]
    F --> G["Candidata<br/>(aceite do QA)"]
    G --> H["prod<br/>(aprovação)"]
    H --> I["Versão liberada<br/>(tag e Release)"]
```

A mesma imagem passa por todos os ambientes. Ela não é reconstruída no caminho. O que roda em
produção é exatamente o que foi testado em dev e homolog.

!!! tip "Em uma frase"
    Você cuida do código. O Hermes cuida do caminho. As pessoas só aprovam.

## Por onde começar

Se você é novo no Hermes, comece pela seção **Comece aqui**, nesta ordem:

| Passo | Página | O que você vai aprender |
|---|---|---|
| 1 | [O Hermes em 5 minutos](comece-aqui/index.md) | O problema que ele resolve e os conceitos mínimos |
| 2 | [Seu primeiro dia](comece-aqui/primeiro-dia.md) | Do clone até ver sua mudança em dev |
| 3 | [O ciclo do Hermes](comece-aqui/o-ciclo.md) | Cada etapa até produção, quem age e o que você vê |
| 4 | [Os padrões da plataforma](comece-aqui/padroes.md) | Branch, commit, PR e estrutura do repositório |
| 5 | [Do commit à produção: imagens e rc](explicacao/o-que-vai-para-producao.md) | Como a imagem nasce, o que é um rc e o que vai para produção |

Depois disso, use as outras seções conforme a necessidade:

| Você quer... | Vá para |
|---|---|
| Aprender fazendo, do zero até produção | [Tutoriais](tutoriais/index.md) |
| Resolver uma tarefa específica (aprovar, fazer rollback, pedir waiver...) | [Guias](guias/index.md) |
| Consultar um campo, comando, regra ou tag | [Referência](referencia/index.md) |
| Entender por que a plataforma funciona assim | [Explicação](explicacao/index.md) |

## Como o Hermes funciona por dentro (resumo)

Você não precisa disto no dia a dia, mas ajuda a entender o que aparece no GitHub:

- O **GitHub Actions** só dispara e mostra o resultado.
- Quem decide o que roda, se passa e para onde promover é o **engine**: um programa de linha de
  comando (`hermes`) que roda igual no seu computador e no CI.
- Testes, varreduras de segurança e builds rodam em contêineres, via **Dagger**.

| Repositório | O que é |
|---|---|
| [`hermes-engine`](https://github.com/ever-sandbox/hermes-engine) | O CLI `hermes`, as regras, os workflows reutilizáveis e os templates |
| [`hermes-portal`](https://github.com/ever-sandbox/hermes-portal) | Portal somente leitura: relatórios, ambientes, candidatas e versões |
| `hermes-docs` (este) | Esta documentação |
| `<org>/.github` | Guarda o `hermes-org.yml`, a política da org |

!!! note "Exemplos fictícios"
    Os exemplos usam a org fictícia `acme`, o produto `loja` e o target `loja-api`.
    Troque pelos seus nomes.

!!! info "Versão"
    Esta documentação descreve o engine a partir da versão `hermes/v0.21.0`. Quando um
    comportamento depende de versão, o texto diz qual.
