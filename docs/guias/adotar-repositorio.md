# Adotar um repositório

Este guia coloca um repositório **que já existe** sob o Hermes. No fim, o Hermes testa cada PR
e leva as imagens de `dev` até `prod`, sempre por PR.

## Quando usar este guia

- O repositório já tem código e você quer que o Hermes passe a cuidar do CI/CD dele.
- Você vai trocar um pipeline antigo pelo Hermes.

Se o repositório ainda nem existe, **crie pelo portal**: veja
[Criar um repositório](criar-repositorio.md). Ele já nasce no padrão, sem precisar deste guia.
Para montar tudo à mão, siga o [tutorial do zero à produção](../tutoriais/do-zero-ao-prod.md).

## O que você precisa antes

- [ ] **A org já está preparada.** Alguém da plataforma já rodou `hermes setup org` (veja
      [Preparar uma org nova](preparar-org.md)). Se você não sabe, pergunte ao time da
      plataforma.
- [ ] **Acesso ao `hermes-org.yml`.** Você vai incluir o repositório nele. Sem acesso, peça a
      quem cuida desse arquivo.
- [ ] **Pelo menos um target que o Hermes reconhece.** Um target é uma parte do repositório que
      dá para construir (um serviço, um front-end, uma biblioteca). O Hermes reconhece pelos
      arquivos: `.sln`/`.csproj` (.NET), `pom.xml` ou `build.gradle(.kts)` (Java) e
      `angular.json` (Angular).
- [ ] **Um `Dockerfile` no target**, se ele vai ser implantado em algum ambiente.
- [ ] **O CLI `hermes` instalado** na mesma versão da org. Confira com `hermes --version`.

!!! note "Monorepo: siga o padrão de pastas"
    Num monorepo, os targets ficam em `apps/<categoria>/<target>/`,
    `apps/<categoria>/<bc>/<sub>/` ou `shared/libraries/<lib>/`. Fora desse padrão o Hermes
    ainda funciona, mas o ID do target vira o caminho com `-` no lugar de `/`, e o
    `hermes doctor` avisa. Veja [os padrões da plataforma](../comece-aqui/padroes.md).

## O caminho completo

```mermaid
flowchart TD
    A["1. Incluir o repo em governanca.repositorios"] --> B["hermes setup org --apply"]
    B --> C["2. hermes init numa branch"]
    C --> D["3. Revisar o hermes.yml"]
    D --> E["4. validate, doctor e plan"]
    E --> F["5. Remover o CI antigo"]
    F --> G["6. Abrir o PR e fazer o merge com Hermes CI verde"]
    G --> H["7. hermes setup org --apply de novo"]
    H --> I["Pronto: ruleset e environments criados"]
```

## Passo a passo

1. **Inclua o repositório na governança.** Abra o `hermes-org.yml`, adicione o nome do
   repositório na lista `governanca.repositorios` e aplique:

    ```bash
    hermes setup org acme --config hermes-org.yml --apply
    ```

    Sem `--apply`, o comando só mostra o que faria. É um jeito seguro de conferir antes.

2. **Crie uma branch e gere os arquivos do Hermes:**

    ```bash
    git switch -c chore/adotar-hermes
    hermes init --org hermes-org.yml --nivel bronze --modo observe
    ```

    - O `init` cria o `hermes.yml`, o `.hermes/waivers.yml`, os workflows
      `.github/workflows/hermes.yml`, `.github/workflows/hermes-rollback.yml` e
      `.github/workflows/hermes-promover.yml` (promoção sob demanda) e a base do Kustomize de
      cada target com `Dockerfile`.
    - Com `--org`, a versão do engine (`engine.ref`) é copiada do `hermes-org.yml`. Se a org
      está atrasada, o repositório também fica. Para outra versão, use `--engine-ref`.
    - O `init` **nunca sobrescreve** um arquivo que já existe. Pode rodar de novo sem medo.
    - `--modo observe` é o jeito mais tranquilo de começar: os gates rodam e informam, mas só
      `compliance` e `secrets` bloqueiam o PR.

3. **Revise o `hermes.yml`.** Confira três coisas:

    - a cadeia de ambientes (por exemplo `dev` → `homolog` → `prod`);
    - quem aprova produção (`aprovadores`) e quem aceita a candidata (`aceite`);
    - o smoke de cada target (`alvos.smoke`), que testa se o serviço subiu.

    Todos os campos estão na [referência do hermes.yml](../referencia/hermes-yml.md).

4. **Confira tudo no seu computador:**

    ```bash
    hermes validate                        # os arquivos estão no formato certo?
    hermes doctor                          # o repositório está pronto para o Hermes?
    git add -A && git commit -m "chore: adota o Hermes"
    hermes plan --base origin/main --why   # o que o CI vai rodar, e por quê
    ```

    - `hermes validate` sem saída e com código 0 = tudo certo.
    - O `plan` compara commits, então rode depois do commit. Antes, ele falha com
      `hermes.yml não existe na base nem no head`.

    Se o repositório tem um `Makefile` como o do repositório de exemplo, `make doctor` e
    `make plan` fazem o mesmo.

5. **Remova o CI antigo** que faz o mesmo trabalho. Assim você não fica com dois pipelines
   brigando. Não coloque lógica no `.github/workflows/hermes.yml`: ele é um "caller fino", e
   cada `run:` dele é só uma chamada ao engine.

6. **Abra o PR** com um título no padrão Conventional Commits, por exemplo
   `chore: adota o Hermes` (título fora do padrão gera `CMT001` e bloqueia). Vai aparecer o achado `GOV001` (informativo): como é a adoção, vale o
   `hermes.yml` do próprio PR. Faça o merge quando o `Hermes CI` estiver verde.

7. **Rode o setup de novo.** Agora que o `hermes.yml` está na `main`, o setup consegue criar o
   ruleset (a proteção da `main`) e os environments do GitHub:

    ```bash
    hermes setup org acme --config hermes-org.yml --apply
    ```

## Como saber que deu certo

- O `hermes doctor` mostra todas as verificações ok: `git`, `contratos`, `caller`, `promover`,
  `teams`, `app`, `alvos`, `padrão` e `kustomize`.
- Em **Settings** do repositório: o ruleset `hermes-main` (em **Rules**), só o squash e o
  *Allow auto-merge* ligados (em **General**) e os environments. O `doctor` não enxerga essas
  configurações do GitHub; sem elas, o `Hermes CI` não é obrigatório e o PR de dev não entra
  sozinho (veja o quadro "Não é owner da org?" no
  [tutorial](../tutoriais/do-zero-ao-prod.md#2-prepare-a-org-com-hermes-setup-org)).
- O PR de adoção teve o `Hermes CI` verde e entrou na `main`.
- Depois do merge, o build roda na `main` e, se algum target tem `Dockerfile`, o Hermes abre o
  PR `hermes: promover dev (<sha7>)`.
- Depois do passo 7, a `main` exige o `Hermes CI` verde para aceitar PRs.

## Depois da adoção

- **Mudanças no `hermes.yml` e nos waivers valem só depois do merge.** Num PR, o Hermes lê a
  governança da branch base (a `main`), não a do PR. Veja
  [governança lida da base](../explicacao/governanca-da-base.md).
- **Suba o modo para `block`** quando os gates estiverem limpos. O contrário não é permitido:
  baixar o nível ou o modo num PR gera `GOV009` e o PR é bloqueado.
- **Imagens antigas não servem.** Se o repositório já tinha imagens publicadas fora do Hermes,
  em `silver` e `gold` só passam na promoção os digests assinados pelo workflow do engine
  (`SIG002`). Promova a partir de um build novo do Hermes.

## Problemas comuns

| O que aparece | Por quê | O que fazer |
|---|---|---|
| `doctor`: `caller usa X e hermes.yml diz Y; alinhe` | A versão do engine no caller é diferente da de `engine.ref` no `hermes.yml` | Deixe as duas iguais |
| `doctor`: `caller sem 'id-token: write'` | Sem essa permissão, o gate `signature` não assina as imagens | Adicione `id-token: write` em `permissions` do caller |
| `doctor`: `caller sem 'pull-requests: write'` | Sem essa permissão o GitHub recusa iniciar o workflow (desde a v0.32.0) | Copie o bloco `permissions` do [caller de referência](../referencia/workflows.md) |
| `doctor`: `caller sem 'deployments: read'` | Sem essa permissão o GitHub recusa iniciar o workflow (desde a v0.35.0) | Copie o bloco `permissions` do [caller de referência](../referencia/workflows.md) |
| Código 4: `O Hermes não avalia sem a configuração da org` | O `.github` da org não existe ou não é legível | Veja [Preparar uma org nova](preparar-org.md) |
| `doctor`: `nenhum alvo encontrado` | Nenhum marcador de stack (`.csproj`, `pom.xml`, `build.gradle`, `angular.json`) | Confira se o target está no repositório e tem o marcador |
| `doctor`: aviso em `padrão` | Target fora de `apps/<categoria>/` ou `shared/libraries/` | Não bloqueia. Mova para o padrão quando puder |
| `init`: `sem registry (--registry ou --org): base do Kustomize não gerada` | O `init` não sabe o prefixo das imagens | Rode com `--org hermes-org.yml` (que tem o `registry`) ou com `--registry` |
| `GOV009` num PR | O PR baixa o nível ou o modo de segurança | Não dá para afrouxar num PR. Só subir |
| `SIG002` na promoção | O digest não foi assinado pelo workflow do engine | Promova a partir de um build novo do Hermes |
| Mudei o `hermes.yml` no PR e nada mudou | A governança vem da base | Faça o merge; vale nos próximos PRs |

Outro problema? Veja [Diagnosticar o Hermes CI vermelho](diagnosticar-hermes-ci.md).
