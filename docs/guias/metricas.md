# Métricas (DORA)

O Hermes mede como o time entrega: quanto tempo uma mudança leva até produção, quantas entregas
saem por semana, quantas deram problema e quanto tempo levou para consertar. São as quatro
**métricas DORA**, um padrão do mercado para medir entrega de software. Junto vêm os indicadores
trunk-based: tamanho dos PRs, idade das branches e quanto tempo a `main` passou verde.

Tudo sai do Git e do GitHub, sem planilha e sem ninguém preencher nada. Desde a v0.41.0
([ADR 0035](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0035-garantias-trunk-based.md)).

## Quando usar este guia

- Você quer saber se o time está entregando mais rápido (ou mais devagar) que no mês passado.
- Você é da org e precisa decidir quando as garantias trunk-based passam de **aviso** para
  **bloqueio**.
- Você viu os números no portal ou no resumo do CI e não sabe o que cada um quer dizer.

## O que você precisa antes

- [ ] Um clone do repositório com histórico completo, na branch padrão atualizada.
- [ ] O CLI `hermes` na v0.41.0 ou mais nova (para rodar no seu computador).
- [ ] Para os números que vêm do GitHub (idade da branch, `main` verde): o `gh` logado.

## O caminho de uma mudança, em números

```mermaid
flowchart LR
    C["Primeiro commit<br/>da branch"] -- "idade da branch<br/>(TBD001)" --> M["Merge do PR<br/>na main"]
    M -- "lead time" --> P["Chega em<br/>produção"]
    P -. "deu problema" .-> F["Rollback ou<br/>hotfix"]
    F -. "MTTR" .-> OK["Produção<br/>corrigida"]
```

A idade da branch mede o trecho **antes** do merge; o lead time mede o trecho **depois**. Os dois
juntos dizem quanto tempo uma ideia leva até o usuário.

## O que cada número quer dizer

Os exemplos são de um repositório do sandbox, numa janela de 30 dias.

| Número | Em palavras simples | Exemplo | Bom sinal |
|---|---|---|---|
| **Lead time** | Do **merge** do PR na `main` até a mudança **chegar em produção**. Só conta PR que muda a imagem de algum target | mediana **0,3 h**, p90 5,0 h (8 PRs) | Baixo e estável |
| **Entregas** | Quantas vezes a produção recebeu uma versão nova: cada commit da `main` que muda o digest de um ambiente de produção conta **uma por ambiente de produção que mudou**. Rollbacks e hotfixes não entram aqui (vão para a taxa de falha) | **8** em 30 dias = **1,9 por semana** | Muitas e pequenas |
| **Taxa de falha** | Das entregas, quantas precisaram de correção: **(rollbacks + hotfixes de produção) ÷ entregas** | 1 ÷ 8 = **12,5 %** | Baixa |
| **MTTR** | Tempo para consertar: da entrega que falhou (a última antes da correção, no mesmo ambiente) até o rollback ou hotfix entrar | mediana **6,7 h** (1 caso) | Baixo |
| **Tamanho do PR** | Linhas acrescentadas + removidas por PR, contadas como no `TBD002` (sem binários e sem `trunk.ignorar`) | mediana **2**, p90 14 (136 PRs) | Abaixo do limite (padrão 400) |
| **Idade da branch** | Dias do commit mais antigo do PR até o merge, como no `TBD001`. Precisa de token | mediana **0 dias** | Abaixo do limite (padrão 3) |
| **`main` verde** | Quanto do tempo a `main` ficou com o `Hermes CI` verde. Cada estado vale até o próximo commit; commit ainda rodando não entra na conta. Precisa de token | **73,7 %** do tempo | Perto de 100 % |
| **Teriam bloqueado** | Quantos PRs da janela seriam barrados se `TBD001`, `TBD002` e `TBD003` estivessem em `block` | `TBD001` 0 · `TBD002` 0 · `TBD003` **2** (de 136) | Perto de zero |

!!! info "Mediana e p90"
    **Mediana** é o valor do meio: metade dos casos ficou abaixo, metade acima. **p90** é o valor
    que 90 % dos casos não passaram: mostra os casos ruins sem deixar um único caso extremo
    dominar. "Amostras" diz quantos casos entraram na conta.

No exemplo, a entrega é rápida (lead time de minutos) e os PRs são pequenos. O ponto fraco é a
`main`: ficou vermelha mais de um quarto do tempo, e 2 PRs entraram com ela vermelha. É exatamente o
que o `TBD003` cobra (veja [A `main` está vermelha](entender-o-vermelho.md#a-main-esta-vermelha-corrija-ou-desfaca)).

### Leia com cuidado

- **É do time, não da pessoa.** Os números medem o processo. Não use para comparar pessoas.
- **Poucas amostras enganam.** Um MTTR com 1 caso é um caso, não uma tendência. Olhe a coluna
  de amostras.
- **"Chegou em produção" é o digest no overlay.** O Hermes conta a partir do commit que muda a
  imagem no overlay de produção. Ele não sabe a hora exata em que o CD (por exemplo, o Argo CD)
  aplicou.
- **PR sem imagem não tem lead time.** Mudança só de documentação ou de configuração do Hermes
  aparece no tamanho do PR, mas não no lead time.
- **Repositório muito ativo.** O Hermes lê no máximo 400 commits da `main`. Passou disso, a janela
  fica menor, e o campo `janela.de` mostra de quando ela começa de verdade.
- **O "teriam bloqueado" é uma estimativa.** Pode diferir um pouco do que a regra diria na hora
  do PR, por três motivos:
    - usa os limites **de hoje** para todos os PRs da janela;
    - julga a `main` pelo `Hermes CI` só do commit **anterior ao merge** (a regra olha os 10
      últimos);
    - não sabe a branch do PR (o squash a perde), então um PR `hotfix/*` conta no `TBD001`.

## Passo a passo: ver no seu computador

1. Atualize a branch padrão:

    ```bash
    git switch main && git pull
    ```

2. Rode, na raiz do repositório:

    ```bash
    GH_TOKEN=$(gh auth token) hermes metricas --repo .
    ```

    Sai um resumo em duas tabelas (**DORA** e **Trunk-based**) e a linha
    `Teriam sido bloqueados com trunk.modo: block: TBD001 0 · TBD002 0 · TBD003 2 (de 136 PRs)`.

3. Quer outra janela ou o documento inteiro?

    ```bash
    GH_TOKEN=$(gh auth token) hermes metricas --repo . --dias 90 --json > metricas.json
    ```

    O JSON tem também a lista `mudancas` (cada PR com lead time, linhas, idade da branch e o que
    teria bloqueado) e `producao_eventos` (cada entrega, rollback e hotfix).

!!! tip "Sem token, ou com `--sem-github`"
    Só o Git: idade da branch e `main` verde ficam `—`. O resto aparece igual. Com o `GH_TOKEN`, o
    Hermes lê também o `hermes-org.yml` da org, e o "teriam bloqueado" usa os limites dela; sem
    token, valem o `hermes.yml` e os padrões.

O comando lê a API uma vez por PR e por commit da janela: um repositório com 130 PRs em 30 dias leva
uns 3 minutos.

## No CI e no portal

Você não precisa rodar nada para ter os números. A cada push na `main`, o job **métricas** do
`ci.yml` do Hermes:

- roda em paralelo à entrega e **fora do veredito**: uma métrica que falha nunca atrasa nem
  reprova nada;
- escreve o resumo em tabela no resumo do job (aba **Summary** da execução);
- publica o artefato **`hermes-metricas`** (`hermes-metricas.json`, o mesmo JSON do `--json`).

O caller não muda: o job vem com a versão do engine. O portal lê o artefato do último push na `main` e
mostra os números na página **Métricas** (`/metricas`), com os mesmos nomes desta página.

## Quando a org liga o `block`

As garantias trunk-based começam em `warn`: avisam no PR e não travam nada. A ideia é usar esse
tempo para medir. Depois de uns **30 dias** de aviso:

```mermaid
flowchart TB
    A["30 dias em warn"] --> B["Olhe 'teriam bloqueado'<br/>de cada repositório"]
    B --> C{"Poucos PRs barrados<br/>em cada regra?"}
    C -- "sim" --> D["PR no .github:<br/>trunk.modo: block<br/>trunk.main_vermelha: block"]
    C -- "não" --> E["Converse com os times,<br/>ajuste limites ou ignorar"]
    E --> A
    D --> F["Acompanhe as métricas<br/>nas semanas seguintes"]
```

1. **Junte os números.** Para cada repositório governado, abra o artefato `hermes-metricas` do
   último push na `main` (ou a página **Métricas** do portal) e anote o `teriam_bloqueado` de cada regra
   e o total de PRs (`trunk.prs`).
2. **Decida regra por regra.** `TBD001` e `TBD002` andam juntas (`trunk.modo`); `TBD003` tem a
   própria chave (`trunk.main_vermelha`). Dá para ligar uma e deixar a outra em aviso.
3. **Use um critério simples.** Uma sugestão: se a regra teria barrado **até uns 5 % dos PRs**,
   ligar `block` não trava o time. Acima disso, primeiro entenda por quê: PRs gerados por
   ferramenta (vão para `trunk.ignorar`), um limite apertado demais para aquele tipo de projeto, ou
   um time que precisa de ajuda com [feature flags](feature-flags.md).
4. **Ligue no `hermes-org.yml`**, num PR no repositório `.github` (veja
   [`trunk`](../referencia/hermes-org-yml.md#trunk)). Só depois que todos os repositórios usarem a
   v0.41.0 ou mais nova.
5. **Avise os times** antes do dia, com o link de
   [Entendendo o vermelho do Hermes](entender-o-vermelho.md#avisos-trunk-based-tbd001-tbd002-e-tbd003).

Um time que já está pronto pode ligar antes, só no próprio repositório: `trunk.modo: block` no
`hermes.yml` é endurecer e entra num PR comum. Um repositório que precisa de mais prazo pede à org:
afrouxar no `hermes.yml` espera a aprovação de alguém da org (`GOV010`).

## Como saber que deu certo

- O comando mostra as duas tabelas, com a janela e os ambientes de produção na primeira linha.
- Com token, a idade da branch e a `main` verde têm número, não `—`.
- No Actions, o push na `main` tem o job **métricas** e o artefato `hermes-metricas`.

## Problemas comuns

| O que aparece | Causa provável | O que fazer |
|---|---|---|
| `✗ hermes.yml não encontrado` | Rodou fora da raiz do repositório | Use `--repo` com o caminho do clone |
| `produção: —` e nenhuma entrega | Nenhum ambiente com `producao: true` no `hermes.yml` | Confira o `ciclo.ambientes` |
| Lead time sem amostras | Nenhum PR com imagem chegou em produção na janela | Aumente a janela (`--dias 90`) ou espere a próxima produção |
| Idade da branch e `main` verde com `—` | Sem token, ou com `--sem-github` | Rode com `GH_TOKEN=$(gh auth token)` |
| Números diferentes do portal | O portal mostra o último push na `main`; você rodou em outro commit ou janela | Atualize a `main` e use a janela padrão (30 dias) |
| O push na `main` não tem o artefato `hermes-metricas` | O cálculo falhou (o passo não reprova o job), ou o job nem rodou porque a **Política** falhou | Não afeta a entrega. Veja o log do job **métricas**; o próximo push tenta de novo |
| `não sei em qual repositório agir` | O clone não tem o remote `origin` do GitHub | Rode dentro do clone ou defina `GITHUB_REPOSITORY=<org>/<repo>` |

Veja também [`hermes metricas`](../referencia/cli.md#hermes-metricas) e
[os padrões da plataforma](../comece-aqui/padroes.md#as-quatro-promessas-e-quem-cobra-cada-uma).
