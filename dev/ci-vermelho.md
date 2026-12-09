# Hermes CI vermelho

Comece pelo **comentário do Hermes** no PR: cada problema tem uma **regra** (um ID como `CMT001`,
com um nome curto) e o **como corrigir**. Esta página é um resumo com os casos que mais aparecem
para quem desenvolve; o guia completo é o [Hermes CI vermelho](https://ever-sandbox.github.io/hermes-docs/guias/diagnosticar-hermes-ci/).

```mermaid
flowchart TD
    A["Hermes CI vermelho"] --> B["Abra o comentário<br/>do Hermes no PR"]
    B --> C{"Qual regra?"}
    C -->|CMT001| D["Corrija o título do PR"]
    C -->|TST001| E["Rode o teste do target<br/>na sua máquina"]
    C -->|BLD001| F["docker build na raiz"]
    C -->|SEC001| G["Tire o segredo<br/>e revogue"]
    C -->|outro| H["Tabela abaixo"]
```

## Onde olhar

Cada gate roda no seu próprio job. Na lista de checks do PR você vê um item por
gate: `hermes / Política`, `hermes / Segredos`, `hermes / Build e testes`... O que falhou fica com
❌, e a descrição do `Hermes CI` já diz o gate e a regra, por exemplo
`1 gate falhou: Segredos (SEC001)`.

1. Clique em **Details** no job com ❌.
2. O **Summary** do job mostra só aquele gate, com o **como corrigir**.
3. O log traz a saída inteira, num grupo por target ou por scanner.
4. Achados com arquivo e linha aparecem como anotação na aba **Files changed**.

## Três tipos de vermelho

| Tipo | Como reconhecer | O que fazer |
|---|---|---|
| Seu código | Bloqueio sem marca no comentário | Corrija na mesma branch e faça push |
| Infraestrutura | `🔧 infraestrutura, não é o seu código` no comentário; `infraestrutura, rode de novo` no `Hermes CI` | **Re-run failed jobs** |
| Aguardando alguém | `⏸️ aguardando alguém` no comentário; `Hermes CI` amarelo com `aguardando aprovação` | Peça a aprovação. Nada a corrigir |

O passo a passo completo está em
[Hermes CI vermelho](https://ever-sandbox.github.io/hermes-docs/guias/diagnosticar-hermes-ci/#passo-a-passo).

## Os mais comuns

| Regra | O que quer dizer | O que fazer |
|---|---|---|
| [`CMT001`](../../referencia/regras/#cmt001) | O título do PR não segue o padrão | Edite o título: `fix(loja-api): corrige o frete`. Veja [o padrão](dia-a-dia.md#2-escreva-o-titulo-do-pr-no-padrao) |
| [`TST001`](../../referencia/regras/#tst001) | O build ou os testes de um target falharam | Abra o job **Build e testes**, o grupo do target no log, e rode o [mesmo comando](build.md#2-o-que-roda-em-cada-target) na sua máquina |
| [`TST001`](../../referencia/regras/#tst001) num target que você não mexeu | Um push anterior não entregou esse target, e o Hermes o pegou de volta | Corrija o target. Até lá, os pushes da `main` reprovam |
| [`BLD001`](../../referencia/regras/#bld001) | A imagem não constrói | `docker build -f <pasta do target>/Dockerfile .` na raiz |
| [`SEC001`](../../referencia/regras/#sec001) | Há um segredo no código | Tire o segredo e **revogue a credencial**. Não tem waiver |
| [`SAS001`](../../referencia/regras/#sas001) | O Semgrep achou um padrão inseguro | Corrija; se for falso positivo, peça um [waiver](gates.md#quando-o-gate-reclama-de-algo-que-nao-da-para-corrigir-agora) |
| [`VUL001`](../../referencia/regras/#vul001) | Uma dependência tem vulnerabilidade grave | Suba a versão da dependência |
| [`SCA001`](../../referencia/regras/#sca001) | Uma dependência tem licença proibida | Troque a dependência ou fale com o time de plataforma |
| [`CFG001`](../../referencia/regras/#cfg001) | O `hermes.yml` tem campo errado | Compare com a [referência](https://ever-sandbox.github.io/hermes-docs/referencia/hermes-yml/) |
| [`CFG012`](../../referencia/regras/#cfg012) | Target com `Dockerfile` sem a base do Kustomize | Crie `infra/kubernetes/kustomize/<ID>/base/` |
| [`GOV008`](../../referencia/regras/#gov008) | Waiver no mesmo PR do código | Mande o waiver num PR separado, antes |
| [`GOV009`](../../referencia/regras/#gov009) | O PR baixa o nível ou o modo de segurança | Não dá para baixar num PR |
| [`GOV010`](../../referencia/regras/#gov010) | O PR afrouxa o ciclo ou o bloco `trunk` do `hermes.yml` | Peça a revisão de um aprovador da org |
| [`INF001`](../../referencia/regras/#inf001) | Uma ferramenta não conseguiu rodar (GitHub, registry ou rede fora) | Não é o seu código. Rode o job de novo |

## Avisos que não bloqueiam

| Regra | O que quer dizer |
|---|---|
| [`REL003`](../../referencia/regras/#rel003) | A versão do target já foi liberada com outro conteúdo; na liberação ele recebe a próxima versão livre |
| [`CAC001`](../../referencia/regras/#cac001) | A imagem foi reconstruída porque não havia prova da anterior. Normal de vez em quando |
| [`ENG001`](../../referencia/regras/#eng001) | Um gate do seu nível ainda não é executado pelo Hermes |
| [`TBD001`](../../referencia/regras/#tbd001) | A branch tem mais de 3 dias (padrão). Integre em pedaços menores; o que não está pronto vai atrás de uma [feature flag](https://ever-sandbox.github.io/hermes-docs/guias/feature-flags/) |
| [`TBD002`](../../referencia/regras/#tbd002) | O PR tem mais de 400 linhas (padrão). Divida: refatoração antes, comportamento depois |
| [`TBD003`](../../referencia/regras/#tbd003) | A `main` está vermelha. Só entram PRs `fix:` ou `revert:`; o aviso diz o commit e o `git revert` que destrava |
| [`DB001`](../../referencia/regras/#db001) a [`DB005`](../../referencia/regras/#db005) | Algo arriscado nas migrações do banco (changeSet antigo alterado, sem rollback, destrutivo...). Veja [Migrações de banco](../../guias/migracoes-de-banco/) |
| [`DB006`](../../referencia/regras/#db006) | O target tem migrações, mas a org ainda não ligou a imagem de migração |
| [`DB007`](../../referencia/regras/#db007) | A cópia do componente `liquibase` do repositório é antiga: uma promoção que só troca a migração não a roda. Copie o componente de novo do engine |

Os `TBD` só avisam até a org decidir bloquear. Quando ela ligar o bloqueio, eles
deixam o `Hermes CI` vermelho. Veja
[Avisos trunk-based](https://ever-sandbox.github.io/hermes-docs/guias/diagnosticar-hermes-ci/#avisos-trunk-based-tbd001-tbd002-e-tbd003).

## Ainda travado?

- Rode `hermes doctor` e `hermes plan --base origin/main --why` na sua máquina.
- A lista completa de regras, cada uma com o seu endereço, está em
  [Regras](https://ever-sandbox.github.io/hermes-docs/referencia/regras/).
- O guia completo, com todos os casos, está em
  [Hermes CI vermelho](https://ever-sandbox.github.io/hermes-docs/guias/diagnosticar-hermes-ci/).
