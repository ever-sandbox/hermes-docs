# O Hermes em 5 minutos

Esta página explica o Hermes para quem nunca mexeu com DevOps. Sem jargão solto: cada termo
técnico vem com uma explicação e uma analogia.

## O problema

Levar código para produção costuma ter muitos passos manuais:

- alguém roda os testes (ou esquece de rodar);
- alguém gera o pacote da aplicação de novo para cada ambiente;
- alguém "sobe" a versão direto no servidor, e ninguém sabe depois quem subiu o quê;
- cada time faz de um jeito diferente.

O resultado: o que roda em produção nem sempre é o que foi testado. E, quando algo quebra,
ninguém sabe dizer o que mudou.

## O que o Hermes faz

O Hermes padroniza esse caminho. Ele faz o trabalho repetitivo sozinho e deixa para as pessoas
só o que precisa de julgamento humano: revisar código, aceitar uma versão e aprovar a produção.

```mermaid
flowchart LR
    subgraph Voce["O que você faz"]
        V1["Escreve o código"]
        V2["Abre o PR"]
        V3["Faz o merge"]
    end
    subgraph Hermes["O que o Hermes faz sozinho"]
        H1["Testa e verifica segurança"]
        H2["Constrói a imagem"]
        H3["Abre os PRs de entrega"]
        H4["Testa se subiu (smoke)"]
        H5["Volta a versão se quebrou"]
        H6["Grava a versão final"]
    end
    subgraph Pessoas["O que exige uma pessoa"]
        P1["Revisar o código"]
        P2["Aceitar a candidata (QA)"]
        P3["Aprovar a produção"]
    end
    Voce --> Hermes --> Pessoas
```

## Os conceitos mínimos

São sete. Com eles você entende tudo o que aparece no GitHub.

### 1. PR (pull request)

**O que é:** um pedido para juntar a sua branch à `main`, a branch principal.

**Analogia:** é como entregar um trabalho para revisão antes de ele ir para a versão oficial.
Ninguém altera a `main` direto. Tudo passa por um PR.

### 2. O check `Hermes CI`

**O que é:** o resultado da verificação que o Hermes faz em todo PR. Aparece na parte de baixo
do PR, junto com os outros checks.

**Analogia:** é o semáforo do PR.

- **Verde:** pode fazer o merge.
- **Vermelho:** o merge fica bloqueado. O resumo do check diz o que falhou e como corrigir.
- **Amarelo:** ainda rodando, ou (desde a v0.40.0) esperando a aprovação de alguém. O merge
  também fica bloqueado.

É o **único** check obrigatório. Os outros que aparecem são detalhes; o `Hermes CI` junta tudo
num veredito só. Desde a v0.40.0, cada verificação (gate) aparece como um check próprio, como
`hermes / Segredos`, com o log só dela. Veja
[Entendendo o vermelho do Hermes](../guias/entender-o-vermelho.md).

### 3. Imagem e digest

**O que é:** a **imagem** é o pacote da sua aplicação, pronto para rodar (um contêiner). O
**digest** é a "impressão digital" dessa imagem: um código único, como `sha256:3f2a...`.

**Analogia:** a imagem é uma caixa lacrada. O digest é o número do lacre. Se alguém trocar uma
vírgula lá dentro, o número muda.

O Hermes constrói a imagem **uma vez**, depois do merge na `main`. Daí em diante, a mesma caixa
(o mesmo digest) passa por todos os ambientes. Por isso, o que roda em produção é exatamente o
que foi testado antes.

!!! tip "Sem mudança, sem caixa nova"
    Se o conteúdo do seu serviço não mudou, o Hermes reaproveita a imagem que já existe, em vez
    de construir outra igual. Isso se chama cache por conteúdo.

### 4. Ambiente

**O que é:** um lugar onde a aplicação roda. O padrão é ter três, em fila:

| Ambiente | Para quê |
|---|---|
| `dev` | Ver a mudança rodando logo depois do merge |
| `homolog` | Testar com calma, como se fosse produção |
| `prod` | Produção, onde os clientes usam |

**Analogia:** é como uma peça de teatro. `dev` é o ensaio, `homolog` é o ensaio geral, `prod` é
a estreia.

Cada ambiente é um arquivo no próprio repositório que diz "neste ambiente roda a imagem com o
digest X". Mudar o ambiente é mudar esse arquivo.

### 5. Promoção por PR

**O que é:** levar uma imagem de um ambiente para o seguinte. No Hermes, cada promoção é um PR
que o próprio Hermes abre, com títulos como `hermes: promover dev (a1b2c3d)`.

**Analogia:** é um pedido de mudança por escrito. Fica registrado quem pediu, quem aprovou,
quando e o quê.

Algumas promoções entram sozinhas (em `dev`, por exemplo). Outras esperam alguém fazer o merge.

### 6. Candidata (e aceite)

**O que é:** antes da produção, o Hermes tira uma **foto congelada** do que está em `homolog`.
Essa foto é a **candidata**: a lista exata das imagens que podem ir para produção. Ela chega
como um PR `hermes: candidata 1 para prod (a1b2c3d)`.

**Analogia:** é a versão final de um documento enviada para assinatura. Depois de enviada,
ninguém mexe nela.

Quem testa (o QA, ou quem o time definir) valida em `homolog` e aprova o PR da candidata. Isso é
o **aceite**, também chamado de UAT. As imagens da candidata ganham a etiqueta `v1.4.0-rc.1`
("release candidate"), só para facilitar a leitura.

### 7. Aprovação de produção

**O que é:** o último portão. O PR `hermes: promover prod com a candidata 1 (a1b2c3d)` só
passa quando uma pessoa autorizada aprova, e essa pessoa **não pode ser o autor** do PR.

**Analogia:** é a regra das duas chaves. Uma pessoa sozinha não consegue colocar algo em
produção.

Depois do merge, o Hermes grava a versão (por exemplo, `loja-api/v1.4.0`) e publica as notas
da versão no GitHub.

## Tudo junto

```mermaid
flowchart LR
    PR["PR + Hermes CI"] --> M["merge"]
    M --> IMG["imagem<br/>(digest único)"]
    IMG --> DEV["dev"]
    DEV --> HML["homolog"]
    HML --> CAND["candidata<br/>(foto congelada)"]
    CAND -- "aceite do QA" --> PROD["prod"]
    PROD -- "aprovação de outra pessoa" --> VER["versão liberada"]
```

Quer entender em detalhe como a imagem nasce, o que é um rc e o que exatamente vai para
produção? Veja [Do commit à produção: imagens e rc](../explicacao/o-que-vai-para-producao.md).

## Próximo passo

- [Seu primeiro dia](primeiro-dia.md): faça sua primeira mudança e veja ela em `dev`.
- [O ciclo do Hermes](o-ciclo.md): cada etapa até produção, com quem age em cada uma.
- [Os padrões da plataforma](padroes.md): como nomear branch, commit e PR.
