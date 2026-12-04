# Auditar as políticas da organização

A organização tem regras de uso do GitHub: como nomear repositórios e times, quem pode criar
repositório, que proteção a branch padrão precisa ter, quais alertas de segurança ficam ligados,
quando um repositório velho deve ser arquivado. Conferir tudo isso à mão, repositório por
repositório, não escala.

Desde a `hermes/v0.28.0`, o Hermes faz essa conferência por você: o comando
`hermes politicas auditar` tira um **retrato** da org, compara com o **catálogo de políticas** e
grava um **relatório de conformidade**, que os administradores do Hermes veem no portal.

!!! info "Auditar não muda nada"
    O comando **só lê** a org. Ele não muda nenhuma configuração, não abre PR e não reprova nada.
    Quem **impõe** uma regra é o Terraform, à parte (veja
    [Etapa 2: impor](#etapa-2-impor-com-terraform)).

## Quando usar este guia

- Você é administrador do Hermes e quer saber o quanto a org segue a política de uso do GitHub.
- Você quer ver o resultado da auditoria no portal, ou dar acesso a ele para outra pessoa.
- Você quer acrescentar uma verificação nova ao catálogo.

Se você é dev e quer entender por que o `Hermes CI` do seu PR ficou vermelho, este não é o guia:
leia [Diagnosticar o Hermes CI vermelho](diagnosticar-hermes-ci.md). As políticas da org não
entram no `Hermes CI`.

## Como funciona, em uma figura

São três arquivos. Pessoas escrevem o catálogo; o Hermes gera o estado; o OPA gera o relatório.

```mermaid
flowchart LR
    CAT["catalogo.yml<br/>(a política, escrita por pessoas)"]
    GH[("Org no GitHub")]
    H["hermes politicas auditar<br/>(só leitura)"]
    EST["estado.json<br/>(retrato da org)"]
    REGO["hermes-politicas/policy<br/>(checagens em Rego)"]
    OPA{{"OPA<br/>opa eval"}}
    CONF["conformidade.json<br/>(resultado)"]
    P["Portal › Políticas<br/>(só administradores)"]

    GH -- "chamadas GET" --> H
    H --> EST
    CAT --> OPA
    EST --> OPA
    REGO --> OPA
    H -. "chama" .-> OPA
    OPA --> CONF
    CONF --> P
    CAT --> P
```

| Arquivo | Quem escreve | O que tem |
|---|---|---|
| `catalogo.yml` | pessoas (o time da plataforma) | A política: código e versão, os **parâmetros** da org (camada, verticais, limites) e a lista de **regras**, cada uma com nível (`DEVE`, `DEVERIA`, `PODE`), o porquê, como é verificada e qual **checagem** a confere |
| `estado.json` | o `hermes politicas auditar` | O retrato da org naquele momento: configurações da org, times, pacotes e, por repositório, visibilidade, arquivos, colaboradores, regras da branch padrão, workflows, environments e alertas de segurança |
| `conformidade.json` | o OPA (e o Hermes acrescenta a proveniência) | Cada regra do catálogo com um `status`, um `motivo` e a lista de `achados` (o que está fora da regra e onde). Desde a v0.33.0, também `coleta`, `valido_ate` e `proveniencia` |

Um pedaço de catálogo, da org fictícia `acme`:

```yaml
version: 1
politica:
  codigo: POL-ACME-GH-001
  titulo: Política de uso do GitHub
  versao: "1.0"
  data: 2026-11-16
parametros:
  camada: green                 # green | red | sandbox | archive
  verticais: [vendas, logistica, cross]
  branch_padrao: main
  aprovacoes_minimas: 1
  excecoes_repos: [.github]     # repositórios fora da auditoria
regras:
  - id: GOV-REPO-001
    dominio: REPO
    titulo: Padrão de nomenclatura
    nivel: DEVE
    porque: Um nome padronizado diz de quem é o repositório e o que ele faz.
    texto: O nome segue <vertical>-<produto>-<componente>, em minúsculas e com hífens.
    verificacao: Nome de cada repositório da org.
    escopo: repo                # enterprise | org | repo | processo
    modo: {atual: auditar, alvo: impor}
    checagem: repo_nome         # nome da checagem em Rego, ou null
```

O exemplo completo (catálogo, estado e relatório) está em
[`hermes-politicas/exemplos/acme`](https://github.com/ever-sandbox/hermes-politicas/tree/main/exemplos/acme).

## Por que as regras ficam fora do Hermes (OPA e Rego)

As checagens não estão no código do Hermes. Elas ficam no repositório
[`hermes-politicas`](https://github.com/ever-sandbox/hermes-politicas), escritas em
[Rego](https://www.openpolicyagent.org/docs/latest/policy-language/), a linguagem do
[OPA (Open Policy Agent)](https://www.openpolicyagent.org/), uma ferramenta aberta e muito usada
para avaliar regras. A decisão está na
[ADR 0023](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0023-politicas-da-org.md).

Isso traz três vantagens:

- **A regra muda sem nova versão do Hermes.** Ajustar uma checagem é um PR no
  `hermes-politicas`, não um release do engine.
- **Nada fica preso ao Hermes.** O Hermes só coleta o estado e chama o OPA. Qualquer ferramenta,
  ou você no terminal, avalia as mesmas regras com o mesmo resultado:

    ```sh
    opa eval --format json \
      -d hermes-politicas/policy \
      -d catalogo.yml \
      -i estado.json \
      'data.hermes.politicas.relatorio'
    ```

- **Cada checagem é testada sozinha** (`opa test`), com casos conforme, não conforme e sem dado.

### Etapa 2: impor com Terraform

Toda regra começa em `modo: {atual: auditar}`. A ideia é **auditar por pelo menos 30 dias**: ver o
que está fora, corrigir com calma e combinar exceções. Depois, a regra que estiver pronta passa para
`impor`, e quem aplica a configuração na org é o **Terraform** (provider `integrations/github`), na
pasta [`terraform/`](https://github.com/ever-sandbox/hermes-politicas/tree/main/terraform) do
`hermes-politicas`, com um módulo por regra.

```mermaid
flowchart LR
    A["auditar<br/>30 dias"] --> B["catálogo:<br/>modo.atual: impor"]
    B --> C["gerar o tfvars<br/>a partir do catálogo"]
    C --> D["terraform plan<br/>revisado por outra pessoa"]
    D --> E["terraform apply"]
    E --> F["a próxima auditoria<br/>confirma"]
```

| Quem cuida | De quê |
|---|---|
| Terraform | Configurações da org, permissões do Actions e rulesets **da org**, só nos repositórios listados em `repos_governados` do catálogo |
| `hermes setup org` | O que é do Hermes em cada repositório: `hermes-main`, environments, variables, secret scanning. Também os rulesets `hermes-org` (no `.github`) e `hermes-tags` (no engine) |
| Só auditoria | Regras que o GitHub não impõe ou que são por repositório (nomes, arquivos) |

!!! warning "Antes do primeiro `apply`"
    Leia o [README do Terraform](https://github.com/ever-sandbox/hermes-politicas/blob/main/terraform/README.md):
    quais regras têm módulo, o que precisa do plano do GitHub, onde guardar o state e como voltar
    atrás. O tfvars, o state e o catálogo reais ficam fora dos repositórios públicos. O Hermes e o
    CI **nunca** rodam `apply`.

## O que você precisa antes

- [ ] O Hermes na `hermes/v0.28.0` ou mais nova (`hermes --version`).
- [ ] Um token com leitura da org em `GH_TOKEN` (por exemplo, `export GH_TOKEN=$(gh auth token)`).
      Para ver permissões da org e pacotes, o token precisa ser de um **owner** da org. Sem
      acesso a um dado, ele vem vazio e a regra fica `a_verificar`; nada é inventado. Um token que não
      administra a org não vê membros e times ocultos: essas listas também vêm vazias.
- [ ] Desde a v0.33.0, o `hermes-politicas` atualizado: regras antigas não conferem se a coleta está
      completa.
- [ ] Uma cópia do repositório `hermes-politicas` (para a pasta `policy/`).
- [ ] O catálogo da sua org, **num lugar privado** (veja [Segurança](#seguranca-dados-reais-ficam-fora-dos-repositorios-publicos)).
- [ ] Para rodar o OPA: Docker funcionando (modo `container`, o padrão) **ou** o binário
      [OPA 1.x](https://github.com/open-policy-agent/opa/releases) no `PATH` (modo `local`).

## Passo a passo

1. Baixe as regras:

    ```sh
    git clone https://github.com/ever-sandbox/hermes-politicas.git
    ```

2. Escreva o catálogo da sua org numa pasta **fora** de qualquer repositório público. O jeito
   mais fácil é copiar o exemplo e ajustar os parâmetros:

    ```sh
    mkdir -p ~/politicas-acme
    cp hermes-politicas/exemplos/acme/catalogo.yml ~/politicas-acme/catalogo.yml
    ```

3. Rode a auditoria:

    ```sh
    export GH_TOKEN=$(gh auth token)
    hermes politicas auditar \
      --org acme \
      --catalogo ~/politicas-acme/catalogo.yml \
      --regras hermes-politicas/policy \
      --saida ~/politicas-acme
    ```

4. Leia o resumo no terminal. Ele traz a contagem por status e, por domínio, as regras não
   conformes:

    ```text
    estado coletado: /home/voce/politicas-acme/estado.json
    Conformidade da org acme: conforme 10 · parcial 0 · nao conforme 5 · a verificar 30 · nao aplicavel 0
      ACT: GOV-ACT-002, GOV-ACT-003
      BR: GOV-BR-001, GOV-BR-002
      REPO: GOV-REPO-001
      relatório válido até 2026-12-10T10:30:00Z
    relatório: /home/voce/politicas-acme/conformidade.json
    ```

5. Abra o `conformidade.json` (ou o portal, no passo seguinte) para ver os achados de cada regra.

6. Para ver no portal, aponte o portal para a mesma pasta (veja [Ver no portal](#ver-no-portal)).

### As opções do comando

```
hermes politicas auditar --org ORG --catalogo catalogo.yml --regras policy/ --saida DIR
                         [--historico DIR] [--opa container|local] [--apenas-coletar]
```

| Flag | Padrão | Descrição |
|---|---|---|
| `--org` | obrigatório | Org do GitHub auditada |
| `--catalogo` | obrigatório | O `catalogo.yml` |
| `--regras` | obrigatório | A pasta `policy/` do `hermes-politicas` (checagens em Rego) |
| `--saida` | obrigatório | Pasta onde gravar `estado.json` e `conformidade.json` |
| `--historico` | — | Guarda também uma cópia datada em `DIR/<org>/` (por exemplo `20261203T103000Z-conformidade.json`). Nunca troca uma que já existe. Use uma pasta privada (desde a v0.33.0) |
| `--opa` | `container` | `container`: OPA numa imagem fixada por digest, via Dagger (precisa de Docker). `local`: usa o `opa` do `PATH` |
| `--apenas-coletar` | — | Só grava o `estado.json`, sem chamar o OPA |

### Códigos de saída

Auditar **não reprova**: o comando sai com `0` mesmo com regras não conformes.

| Código | Quando |
|---|---|
| `0` | Coletou e (sem `--apenas-coletar`) gravou o relatório, com ou sem regras não conformes |
| `2` | Configuração: `--regras` não é uma pasta, catálogo não encontrado, catálogo sem a lista `regras` ou relatório do OPA em formato inesperado |
| `4` | Infraestrutura: `GH_TOKEN` ausente, falha na API do GitHub ou o OPA falhou (ou não foi encontrado com `--opa local`) |

## Como ler o resultado

Cada regra do catálogo recebe um `status`:

| Status | Quer dizer | O que fazer |
|---|---|---|
| `conforme` | A checagem rodou e não achou nada fora da regra | Nada |
| `nao_conforme` | A checagem achou pelo menos um problema. Os `achados` dizem onde (`alvo`, como `repo vendas-loja-front`) e o quê (`mensagem`) | Corrigir o que o achado aponta, ou colocar o repositório em `excecoes_repos` se for uma exceção combinada |
| `a_verificar` | Faltou um dado, a coleta ficou incompleta ou não há checagem automática. O `motivo` diz por quê | Rode com um token que enxergue tudo, confira à mão ou escreva uma checagem nova |
| `nao_aplicavel` | A regra não vale para esta org (por exemplo, só para a camada `archive`) | Nada |
| `parcial` | Previsto no formato | — |

Os motivos de `a_verificar`:

| Motivo | Por quê |
|---|---|
| `exige enterprise` | A regra tem `escopo: enterprise` (login único, log de auditoria). Isso é configurado na conta enterprise, acima da org, e o retrato da org não enxerga |
| `processo manual` | A regra tem `escopo: processo` (por exemplo, como pedir uma exceção). É combinado entre pessoas; não há configuração para ler |
| `sem checagem automática` | A regra tem `checagem: null`: ainda ninguém escreveu a checagem em Rego |
| `checagem <nome> não existe nesta versão` | O catálogo aponta para uma checagem que a sua cópia do `hermes-politicas` não tem. Atualize o `hermes-politicas` ou corrija o nome |

Um achado com a mensagem **"não foi possível verificar …"** significa que a API do GitHub não
devolveu aquele dado (em geral, falta de permissão do token). Rode de novo com um token de owner.

### Dá para confiar neste relatório?

Desde a v0.33.0, o próprio relatório responde a três perguntas:

| Pergunta | Campo | Como ler |
|---|---|---|
| Viu tudo? | `coleta` | `completa: false` traz o `motivo`. Se o token não vê todos os repositórios da org, as regras de repositório ficam no máximo `a_verificar`: coleta parcial **nunca** vira `conforme`. O terminal avisa `⚠ coleta incompleta` |
| Ainda vale? | `valido_ate` | 7 dias depois da coleta, por padrão (`validade_relatorio_dias` no catálogo). Depois disso, audite de novo |
| Feito com o quê? | `proveniencia` | Versão do engine, commit e hash das regras, hash do catálogo e do estado. Commit `null` = as regras foram editadas ou não estão num git |

Guarde o histórico com `--historico` para mostrar desde quando uma regra é auditada (os 30 dias antes
de impor, por exemplo). O que uma action de terceiro usa **por dentro** não é lido.

!!! note "Repositórios que ficam de fora"
    Repositórios arquivados só entram na regra de arquivamento (`lcy_archive`). Repositórios
    listados em `parametros.excecoes_repos` não entram em nenhuma checagem.

## Ver no portal

O portal tem o item de menu **Políticas** (`/politicas`): as orgs auditadas e, em cada uma, a
contagem por status, as regras por domínio, os repositórios com violação e os achados. O item só
aparece para os **administradores do Hermes**.

1. Liste os administradores no `hermes-org.yml`, campo
   [`administradores`](../referencia/hermes-org-yml.md#campos): logins (`ana`) ou times no
   formato `org*time` (`acme*plataforma`). Publique com `hermes setup org acme --config hermes-org.yml --apply`.

    ```yaml
    administradores: [acme*plataforma, ana]
    ```

2. No servidor do portal, ligue a área e aponte a pasta. Ela vem **desligada**:

    ```bash
    HERMES_PORTAL_POLICIES_ENABLED=true
    HERMES_PORTAL_POLICIES_DIR=/dados/politicas
    ```

    O portal **nunca** busca catálogo e relatório no GitHub: lê desta pasta, com uma subpasta por
    org:

    ```text
    /dados/politicas/
    ├── catalogo.yml               # catálogo padrão (texto das regras)
    ├── acme/conformidade.json     # relatório da org acme
    └── acme/catalogo.yml          # opcional: catálogo só desta org
    ```

    Para gravar direto no lugar certo, use `--saida /dados/politicas/acme`. Um `conformidade.json`
    na raiz (layout antigo) ainda funciona.
3. Entre no portal com o GitHub. Se o seu login estiver na lista, ou se você for membro ativo do
   time listado, o menu **Políticas** aparece.

Para quem não é administrador, o item some do menu e as páginas de políticas respondem **404**
(como se não existissem). Sem login com GitHub configurado no portal, ninguém é administrador.
O padrão de `administradores` é vazio: ninguém vê.

!!! warning "Confira a data"
    O portal mostra o último relatório que está na pasta, seja de hoje ou de meses atrás. Ele ainda não
    mostra o `valido_ate` nem a `coleta`: confira no arquivo. A
    auditoria não roda sozinha: combine com o time quem a roda e de quanto em quanto tempo.

## Segurança: dados reais ficam fora dos repositórios públicos

O catálogo real e os arquivos gerados têm **dados internos**: nomes de times, de pessoas, de
repositórios e configurações da org. Por isso:

- Guarde o `catalogo.yml` real, o `estado.json` e o `conformidade.json` numa pasta local ou num
  repositório **privado**. Nunca num repositório público, nem no `hermes-politicas`.
- O `hermes-politicas` já ignora `*.local.yml` e a pasta `local/`, para evitar acidentes.
- Exemplos, testes e documentação usam só a org fictícia `acme`.
- O portal lê os arquivos de uma pasta local do servidor e só mostra para administradores.

## Como saber que deu certo

- O comando saiu com `0` e mostrou `estado coletado: ...` e `relatório: ...`.
- A pasta `--saida` tem `estado.json` e `conformidade.json`.
- No portal, logado como administrador, **Políticas** mostra a mesma contagem do terminal.

## Acrescentar uma verificação nova

Uma regra com `checagem: null` fica sempre `a_verificar`. Para automatizar:

1. Escreva a checagem em `hermes-politicas/policy/<nome>.rego`, com testes.
2. No catálogo, troque `checagem: null` por `checagem: <nome>`.
3. Rode a auditoria de novo.

O passo a passo completo (formato dos achados, auxiliares, testes e `make tudo`) está no
[README do `hermes-politicas`](https://github.com/ever-sandbox/hermes-politicas#como-adicionar-uma-checagem).
O Hermes não muda: ele encontra a checagem pelo nome.

## Problemas comuns

| Mensagem | O que fazer |
|---|---|
| `✗ infraestrutura: defina GH_TOKEN ...` | `export GH_TOKEN=$(gh auth token)` e rode de novo |
| `✗ infraestrutura: OPA: opa não encontrado no PATH ...` | Instale o OPA 1.x ou use `--opa container` (o padrão) |
| `✗ infraestrutura: OPA: opa eval falhou no contêiner ...` | Confira se o Docker está rodando; ou use `--opa local` |
| `✗ config: --regras não é um diretório: ...` | Aponte `--regras` para a pasta `policy/` do `hermes-politicas` |
| `✗ config: ...: catálogo sem a lista 'regras'` | O catálogo precisa da lista `regras` (veja o exemplo da `acme`) |
| `⚠ coleta incompleta: ...` | O token não vê tudo: rode com um de owner que alcance todos os repositórios |
| `⚠ estas regras não conferem se a coleta está completa` | Atualize sua cópia do `hermes-politicas` (`git pull`) |
| `histórico já tem ...` | Espere um segundo e rode de novo |
| Muitas regras com "não foi possível verificar" | O token não é de owner da org; rode com um token que seja |
| Regra `a_verificar` com "checagem ... não existe nesta versão" | Atualize sua cópia do `hermes-politicas` (`git pull`) ou corrija o nome no catálogo |
| O menu **Políticas** não aparece no portal | Confira se `HERMES_PORTAL_POLICIES_ENABLED=true` está no servidor do portal, se você está logado com o GitHub e se seu login ou time está em `administradores` do `hermes-org.yml` publicado |
