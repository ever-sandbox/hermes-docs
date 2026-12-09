# Liberar um digest em quarentena

Quando um [rollback](rollback.md) tira uma imagem de um ambiente, o digest dela fica em
**quarentena** ali: não volta por promoção, candidata, outro rollback nem PR à mão. É como um lote
recolhido da prateleira: alguém precisa dizer que ele pode voltar. Desde a `hermes/v0.33.0`.

## Quando usar este guia

- O rollback foi por outro motivo (o banco caiu, o smoke falhou por rede) e **a imagem era boa**.
- Um PR parou com `QUA001`, ou a promoção disse que o digest está em quarentena.

!!! tip "O defeito era mesmo da imagem?"
    Então não libere nada: corrija o código e siga o ciclo normal. O build corrigido tem outro
    conteúdo e entra sem liberação.

## O que você precisa antes

- [ ] Um clone com histórico completo, na `main` atualizada.
- [ ] O CLI `hermes` na v0.33.0 ou mais nova (o comportamento abaixo é o da v0.34.0).
- [ ] Um aprovador de produção que não seja você (vale para qualquer ambiente, até `dev`).

## Visão geral

```mermaid
flowchart LR
    RB["Merge do rollback"] --> Q["Digest em quarentena"]
    Q --> D{"A imagem era boa?"}
    D -- "não" --> C["Corrija: build novo"]
    D -- "sim" --> PR["PR só com o arquivo<br/>.hermes/quarentena/"]
    PR --> AP["Aprovador de produção<br/>(QUA003)"]
    AP --> L["Merge: digest liberado"]
    L --> P["O push do merge retoma<br/>só esse target"]
```

## Passo a passo

1. Veja o que está em quarentena e o arquivo pronto:

    ```bash
    git switch main && git pull
    hermes quarentena
    ```

    ```text
    loja-api@dev: sha256:9f2c4e1a77b0… foi rejeitado em dev pelo rollback 1a2b3c4 (quarentena)
      para liberar, num PR próprio, .hermes/quarentena/dev-loja-api-1a2b3c4.yml:
        alvo: loja-api
        ambiente: dev
        digest: sha256:9f2c...
        motivo: descreva por que o digest pode voltar (mínimo de 20 caracteres)
        rollback: 1a2b3c4...
    ```

2. Crie o arquivo com o conteúdo mostrado, com o **digest e o commit completos**, e troque o motivo
   (20 a 500 caracteres):

    ```yaml title=".hermes/quarentena/dev-loja-api-1a2b3c4.yml"
    ambiente: dev
    alvo: loja-api
    digest: sha256:9f2c...          # os 64 caracteres
    rollback: 1a2b3c4...            # commit do rollback na main, os 40 caracteres
    motivo: "a falha era do banco, não da imagem"
    ```

3. Abra um PR **só com esse arquivo**:

    ```bash
    git switch -c chore/libera-loja-api
    git add .hermes/quarentena
    git commit -m "chore: libera o digest da loja-api em dev"
    git push -u origin HEAD
    gh pr create --fill
    ```

4. Peça a aprovação a alguém de `aprovadores` de produção. Você não conta, nem quem empurrou commit
   no PR. Sem lista (nem padrão da org), vale qualquer outro revisor. Depois, faça o merge.

5. O próprio push do merge retoma **só o target liberado**, naquele ambiente (desde a v0.34.0, em
   qualquer ambiente, se ele não está congelado):
    - **primeiro ambiente** (por exemplo `dev`): pelo build;
    - **outros ambientes:** pela promoção do digest que está no ambiente anterior. Para produção, pela
      candidata.

    Até a v0.33.0, fora do primeiro ambiente era preciso pedir a
    [promoção sob demanda](promover-sob-demanda.md). Ela continua disponível, se a retomada não vier.

## Como saber que deu certo

- `hermes quarentena` na `main` não lista mais o digest (ou diz `nenhum digest em quarentena`).
- O PR de promoção leva o target.

## Bom saber

- A liberação vale para **aquele** rollback. Se o digest for rejeitado de novo, precisa de outra.
- O arquivo não muda nem some depois do merge.
- A rejeição do ambiente **anterior** também barra: um digest rejeitado em `dev` não entra em
  `homolog`. Libere onde ele foi rejeitado. Para o rollback do Hermes e o hotfix, só conta o próprio
  ambiente.
- A quarentena sai do histórico do Git, não de um arquivo. Um `git revert` de promoção feito à mão,
  que volta a um digest antigo, também conta como rollback.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| `QUA001` | O PR traz um digest (ou o mesmo código) rejeitado | Promova um build corrigido ou libere o digest |
| `QUA002` `precisa de um PR só dela` | Há outro arquivo no PR | Deixe só arquivos novos de `.hermes/quarentena/` |
| `QUA002` `não corresponde a um digest em quarentena` | Digest, ambiente, target ou commit errado, ou já liberado | Copie de `hermes quarentena` |
| `QUA002` `liberação que já existe não muda nem some` | Você editou ou apagou uma liberação antiga | Desfaça; crie um arquivo novo |
| `QUA002` `inválida (...)` | Digest ou commit curto, motivo curto, campo a mais | Siga o exemplo do passo 2 |
| `QUA003` | Falta a aprovação, ou aprovou quem não conta | Peça a outro aprovador de produção |
| Erro de clone raso | O histórico do Git está cortado | `git fetch --unshallow` |

O porquê: [ADR 0028](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0028-entrega-reconciliada.md).
