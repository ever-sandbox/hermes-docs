---
hide:
  - navigation
  - toc
---

<div class="hermes-hero" markdown>

![Logo do Hermes](assets/hermes-icon.svg){ .hermes-hero__logo }

<div class="hermes-hero__text" markdown>

# Hermes

<p class="hermes-hero__lead">Do pull request à produção por um caminho único, testado e
auditável. Você cuida do código; o Hermes cuida da entrega.</p>

[Sou dev: comece aqui](https://ever-sandbox.github.io/hermes-docs/dev/){ .md-button .md-button--primary }
[Seu primeiro PR](tutoriais/primeiro-pr.md){ .md-button }
[Plataforma, QA e aprovadores](comece-aqui/index.md){ .md-button }

</div>

</div>


O Hermes leva o seu código do pull request até a produção. Você escreve o código e abre o PR.
O Hermes testa, constrói a imagem e prepara a entrega em cada ambiente. As pessoas certas só
entram para revisar e aprovar.

!!! tip "Desenvolve num monorepo e só quer o essencial?"
    O site [Hermes para desenvolvedores](https://ever-sandbox.github.io/hermes-docs/dev/) explica
    só o seu lado: o monorepo e os targets, o que é construído, os gates e o que fazer quando o
    `Hermes CI` fica vermelho.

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

<div class="grid cards" markdown>

-   <svg class="hermes-card-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19l4-1 10-10a2.1 2.1 0 0 0-3-3L6 15l-1 4zM14 6l3 3M4 4h5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg> **Comece aqui**

    ---

    O Hermes em 5 minutos, seu primeiro dia, o ciclo até produção e os padrões da plataforma.

    [Começar →](comece-aqui/index.md)

-   <svg class="hermes-card-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4h6M10 4v5L5 18a1.5 1.5 0 0 0 1.3 2h11.4a1.5 1.5 0 0 0 1.3-2L14 9V4M7.5 14h9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg> **Guias**

    ---

    Receitas para tarefas do dia a dia: aprovar uma produção, fazer rollback, pedir um waiver.

    [Ver os guias →](guias/index.md)

-   <svg class="hermes-card-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h11l3 3v13H5zM8 9h8M8 13h8M8 17h5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg> **Referência**

    ---

    Campos do `hermes.yml`, comandos do CLI, regras, tags e códigos de saída.

    [Consultar →](referencia/index.md)

-   <svg class="hermes-card-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a6 6 0 0 0-3.5 10.9V16h7v-2.1A6 6 0 0 0 12 3zM9.5 19h5M10.5 21h3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg> **Explicação**

    ---

    Por que a plataforma funciona assim: arquitetura, promoção por PR, assinatura e ADRs.

    [Entender →](explicacao/index.md)

</div>

### O roteiro de quem está chegando

Se você é novo no Hermes, faça só isto antes do primeiro PR:

| Passo | Página | Tempo | O que você vai aprender |
|---|---|---|---|
| 1 | [O Hermes em 5 minutos](comece-aqui/index.md) | 5 min | O problema que ele resolve e os conceitos mínimos |
| 2 | [Seu primeiro dia](comece-aqui/primeiro-dia.md) | 15 min | Do clone até ver sua mudança em dev |

**Depois do primeiro PR**, quando quiser entender mais:

| Página | Tempo | O que você vai aprender |
|---|---|---|
| [O ciclo do Hermes](comece-aqui/o-ciclo.md) | 20 min | Cada etapa até produção, quem age e o que você vê |
| [Os padrões da plataforma](comece-aqui/padroes.md) | 20 min | Branch, commit, PR e estrutura do repositório |
| [Do commit à produção: imagens e rc](explicacao/o-que-vai-para-producao.md) | 15 min | Como a imagem nasce, o que é um rc e o que vai para produção |
| [Novidades](novidades.md) | 5 min | O que mudou na última versão, em linguagem simples |

!!! tip "Abrir o portal da sua org"
    O portal do Hermes mostra, num lugar só, o que roda em cada ambiente, as execuções e quem
    aprovou. O endereço é da sua org: pergunte ao time de plataforma. Como ler o portal:
    [Ler o portal](guias/ler-portal.md). Ainda não tem repositório? Peça um pelo portal:
    [Criar um repositório](guias/criar-repositorio.md).

Depois disso, use as outras seções conforme a necessidade:

| Você quer... | Vá para |
|---|---|
| Aprender fazendo: o seu primeiro PR ou, para administradores, do zero até produção | [Tutoriais](tutoriais/index.md) |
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
| [`hermes-portal`](https://github.com/ever-sandbox/hermes-portal) | Portal: relatórios, ambientes, candidatas e versões. Só escreve para disparar uma promoção e para abrir o pedido de um repositório novo |
| `hermes-docs` (este) | Esta documentação |
| [`hermes-politicas`](https://github.com/ever-sandbox/hermes-politicas) | As políticas de uso do GitHub em Rego e Terraform |
| `<org>/.github` | Guarda o `hermes-org.yml`, a política da org |

!!! note "Diagramas no Backstage"
    As páginas têm muitos diagramas. No Backstage (TechDocs), eles só aparecem desenhados se o
    portal tiver o addon de Mermaid do TechDocs; sem ele, você vê o código do diagrama. Nesse caso,
    leia a mesma página no [site publicado](https://ever-sandbox.github.io/hermes-docs/), onde os
    diagramas são desenhados e podem ser ampliados.

!!! note "Exemplos fictícios"
    Os exemplos usam a org fictícia `acme`, o produto `loja` e o target `loja-api`.
    Troque pelos seus nomes.

!!! info "Versão"
    Esta documentação descreve o engine na versão `hermes/v0.43.1`. Quando um comportamento
    apareceu numa versão recente, o texto diz qual.
