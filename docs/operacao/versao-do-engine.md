# Atualizar e voltar a versão do engine

## Quando usar

- Saiu uma versão nova do engine e você vai levá-la aos repositórios.
- A versão nova deu problema e você quer voltar.

## O que você precisa

- [ ] As notas da versão (as Releases do engine).
- [ ] Permissão para abrir PR nos repositórios e no `.github`.

!!! info "Cada repositório tem a sua versão"
    A versão fica fixa em cada repositório (`hermes.yml` e callers). A da org (`engine.ref` no
    `hermes-org.yml`) vale para o `hermes init` e para a governança diária. Por isso dá para
    atualizar um repositório por vez.

## A ordem que importa

Os arquivos são lidos em modo **estrito**: um engine antigo recusa um campo que não conhece.

```mermaid
flowchart LR
    A["1. Um repositório piloto"] --> B["2. Os outros, um a um"]
    B --> C["3. engine.ref da org"]
    C --> D["4. Campos novos no hermes-org.yml"]
```

Nunca publique um campo novo no `hermes-org.yml` (passo 4) antes do passo 2 terminar: o CI de todo
repositório atrasado para.

## Passo a passo: atualizar

1. **No repositório piloto**, num PR só com isto:
    - `engine.ref` no `hermes.yml`;
    - a tag no `uses:` **e** o `engine-ref` dos três callers (os três valores iguais);
    - as linhas novas dos callers. Veja a tabela em
      [Workflows e caller](../referencia/workflows.md#caller-do-repositorio).
2. Rode `hermes doctor` com o CLI na versão nova e faça o merge.
3. **Acompanhe uma entrega completa** até homolog no piloto.
4. Repita nos outros repositórios.
5. Suba o `engine.ref` do `hermes-org.yml` e rode `hermes setup org acme --config hermes-org.yml --apply`.
6. Só então use os campos novos na org.

### Subindo para a v0.32.0

| O que muda | O que fazer |
|---|---|
| O caller precisa de `pull-requests: write` | Sem ela o GitHub **recusa iniciar** o workflow |
| O `hermes-org.yml` precisa ser lido | Deixe o `.github` legível **antes** |
| `.semgrepignore`, `nosemgrep`, `.trivyignore`, `.gitleaks*` não dispensam mais | Faça o merge dos waivers **antes** |
| O cache por conteúdo muda para quem tem `global.json`, `Directory.*`, `nuget.config` ou lock na raiz | As imagens são reconstruídas uma vez |
| Aprovador por time | Configure o App Hermes Leitura, ou liste logins |
| Apps no lugar do PAT | Opcional. Veja [Criar os GitHub Apps](../guias/configurar-apps.md) |

## Passo a passo: voltar

1. **Um repositório:** reverta o PR da atualização **inteiro** (`gh pr revert <número>`, ou o botão
   **Revert**). Não troque só o número: um workflow antigo não conhece os secrets que o caller novo
   repassa, e o GitHub recusa iniciá-lo. Se o `hermes.yml` ganhou campos novos depois, tire-os no
   mesmo PR.
2. **A org:** se o `hermes-org.yml` já usa campos novos, **tire-os primeiro** e faça o merge. Depois
   volte o `engine.ref` e, por fim, os repositórios.
3. Com `permitir_pat: false` publicado, versões anteriores à v0.32.0 não leem o arquivo e não sabem
   usar o App: volte o campo e garanta o PAT de reserva antes.

As imagens já publicadas continuam valendo: a assinatura aceita qualquer tag de versão do engine.

### A versão do engine é que está ruim

As tags `hermes/v*` não mudam de lugar (ruleset `hermes-tags`). A correção sai **sempre** numa versão
nova. Enquanto isso, volte os repositórios. Se a suspeita é de versão **comprometida**, e não só com
defeito:

1. volte os repositórios e congele `prod` (`ciclo.entrega.pausar`);
2. liste o que foi construído com ela: `engine.ref` no `hermes-report.json` de cada execução;
3. reconstrua a partir da versão boa. A assinatura antiga **continua válida**, então não confie só
   nela;
4. trate as credenciais que aqueles jobs alcançavam como [vazadas](segredo-vazado.md).

## Como saber que deu certo

- `hermes doctor` verde, com `usa o engine hermes/vX.Y.Z`.
- O `Hermes CI` do PR ficou verde e o rodapé do comentário mostra a versão.
- Depois do merge, a entrega abriu o PR de promoção (ou disse "nada a promover").

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| **Startup failure** | Falta uma permissão, ou o caller repassa um secret que a versão não conhece | Compare com o [caller de referência](../referencia/workflows.md) |
| `caller usa X e hermes.yml diz Y; alinhe` | Versões diferentes | Iguale os três valores |
| `engine-ref ... difere da versão do workflow chamado` | `uses:` e `engine-ref` diferentes | Iguale |
| `CFG001` com campo desconhecido, em vários repositórios ao mesmo tempo | O `hermes-org.yml` ganhou um campo novo cedo demais | Tire o campo num PR no `.github` |
| Código 4, `O Hermes não avalia sem a configuração da org` | `.github` ilegível | Deixe-o legível |
| Todas as imagens reconstruíram | Mudança do hash de conteúdo | Normal, uma vez |
