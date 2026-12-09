# Novidades

O que mudou no Hermes, em linguagem simples. A lista técnica completa está no
`CHANGELOG.md` do engine (e nas Releases dele).

## v0.42 (dezembro de 2026)

Quatro novidades. Para o dev, só a primeira aparece no dia a dia; as outras são da plataforma,
mas é bom saber que existem.

### 1. A migração do banco vai junto com a aplicação

Antes, alguém rodava o Liquibase à mão antes de cada implantação. Agora, se o seu target tem a
pasta `infra/database/liquibase/<target>/`, o Hermes:

- **confere no PR** se a migração é segura (avisos [`DB001` a `DB006`](referencia/regras.md#banco-de-dados));
- **empacota** as migrações numa imagem própria, `<target>-banco`, promovida junto com a
  aplicação: dev, homolog e produção rodam o mesmo SQL;
- deixa o **Argo CD rodar a migração antes** de a aplicação nova subir.

```mermaid
sequenceDiagram
    participant PR as PR de promoção
    participant Argo as Argo CD
    participant Job as Job PreSync (migração)
    participant Banco as Banco
    participant App as Aplicação
    PR->>Argo: merge: overlay com os dois digests
    Argo->>Job: antes de tudo, roda a migração
    Job->>Banco: liquibase update
    alt a migração deu certo
        Job-->>Argo: ok
        Argo->>App: sobe a versão nova
    else a migração falhou
        Job-->>Argo: falhou
        Note over Argo,App: a sincronização para aqui:<br/>a versão antiga continua no ar
    end
```

O que fazer: nada para continuar como está (as regras começam só avisando). Para usar, leia
[Migrações de banco](guias/migracoes-de-banco.md). A regra de ouro: **nunca edite um changeSet que
já rodou**, e apague coisas só na versão seguinte (expandir e contrair).

### 2. Quebra-vidro: a porta de emergência

Se o **próprio Hermes** cair e uma correção não puder esperar, um time pequeno de emergência pode
entrar na `main` sem PR. Todo uso abre uma issue de pós-morte, com prazo de 4 horas para voltar ao
normal e 48 horas para explicar o que houve. Veja [Quebra-vidro](guias/quebra-vidro.md).

### 3. Versões novas do Hermes chegam por PR, em anéis

Ninguém mais precisa lembrar de atualizar o Hermes. Um robô abre no seu repositório o PR
`chore(hermes): engine hermes/vA → hermes/vB` quando chega a vez dele:

```mermaid
timeline
    title Quando a versão nova chega ao seu repositório (padrão)
    Dia da Release : anel 0 (sandboxes)
    + 3 dias úteis : anel 1 (times voluntários)
    + 5 dias úteis depois do anel 1 : anel 2 (todos)
```

O PR roda o seu CI com a versão nova e só troca as linhas da versão. Verde: faça o merge. Deu
problema: reverta o PR. Se um anel tiver problema, a plataforma segura os seguintes. Veja
[Atualizar a versão do engine](operacao/versao-do-engine.md#saida-em-aneis-hermes-bump).

### 4. Simular antes de mudar a configuração da org

O `hermes-org.yml` vale para todos os repositórios no merge. Agora, o PR que muda esse arquivo
ganha um comentário dizendo, repositório por repositório, quem **ficaria vermelho**, quem **muda
de comportamento** e o que fica mais frouxo ou mais rígido. Assim a plataforma não pega ninguém de
surpresa. Veja [`hermes org simular`](referencia/cli.md#hermes-org-simular).

### Na v0.42.1

Correções: o merge que liga o banco já constrói a imagem de migração; o `BLD001` da imagem de
migração explica o erro `403` (falta de acesso ao pacote `hermes-liquibase`); e a simulação da org
mostra o efeito de ligar o quebra-vidro.
