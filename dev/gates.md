# Gates

Um **gate** é uma verificação que o código precisa passar. Cada gate tem um nome que não muda,
mesmo se a ferramenta por trás mudar.

## Os gates

| Gate | Pergunta que ele responde | Ferramenta hoje | Código |
|---|---|---|---|
| `compliance` | O repositório e o PR seguem as regras? (título, `hermes.yml`, aprovações...) | o próprio Hermes | `CFG`, `CMT`, `GOV`... |
| `secrets` | Tem senha, token ou chave no código? | gitleaks | `SEC001` |
| `test` | O target compila e os testes passam? | o runner da stack | `TST001` |
| `build` | A imagem constrói a partir do `Dockerfile`? | Docker | `BLD001` |
| `sast` | O código tem padrões inseguros? | Semgrep | `SAS001` |
| `vulnerability` | Alguma dependência tem falha grave conhecida? | Trivy | `VUL001` |
| `sca` | Alguma dependência tem licença proibida? | Trivy | `SCA001` |
| `sbom` | A lista de componentes da imagem foi gerada? | Syft | `SBM001` |
| `signature` | A imagem foi assinada no build? | cosign | `SIG001`, `SIG002` |
| `dast` | A aplicação rodando resiste a ataques comuns? | ainda não executado | `ENG001` (aviso) |

Desde a v0.38.1, cada gate roda no seu próprio job e aparece na lista de checks do PR (o
`compliance` como **Política**, o `secrets` como **Segredos**, o `test` como **Build e testes**...).
Veja [onde olhar quando um deles falha](ci-vermelho.md#onde-olhar).

## Níveis: quais gates rodam no seu repositório

O `hermes.yml` do repositório escolhe um **nível**. Cada nível tem tudo do anterior e mais um pouco.

| Gate | wood | bronze | silver | gold |
|---|---|---|---|---|
| `compliance` | bloqueia | bloqueia | bloqueia | bloqueia |
| `secrets` | bloqueia | bloqueia | bloqueia | bloqueia |
| `build` | bloqueia | bloqueia | bloqueia | bloqueia |
| `test` | – | bloqueia | bloqueia | bloqueia |
| `sast` | – | bloqueia | bloqueia | bloqueia |
| `sca` | – | informa | bloqueia | bloqueia |
| `sbom` | – | informa | informa | bloqueia |
| `vulnerability` | – | – | bloqueia | bloqueia |
| `signature` | – | – | bloqueia | bloqueia |
| `dast` | – | – | informa | bloqueia |

`–` = não roda. **Informa** = roda e mostra o resultado, sem bloquear.

## Modos: bloquear, avisar ou só observar

Além do nível, o repositório escolhe um **modo**, para adotar os gates aos poucos:

| Modo | O que acontece com um gate que "bloqueia" |
|---|---|
| `observe` | Roda e só informa |
| `warn` | Roda e avisa no PR, sem bloquear |
| `block` | Bloqueia o merge |

**`compliance` e `secrets` bloqueiam sempre**, em qualquer modo.

```yaml title="hermes.yml (trecho)"
seguranca:
  nivel: silver
  modo: block
```

!!! info "A org define um piso"
    A org define um nível e um modo **mínimos**. O repositório pode pedir mais, nunca menos. Pedir
    menos não rebaixa nada e ainda gera o aviso `POL001`. Um PR que tenta baixar o nível é barrado
    (`GOV009`).

## Quando o gate reclama de algo que não dá para corrigir agora

Use um **waiver**: uma exceção escrita, com dono e prazo, em `.hermes/waivers.yml`.

```yaml
version: 1
waivers:
  - regra: sast                          # o gate
    alvo: apps/backend/legado-api        # o target; sem alvo = repositório inteiro
    dono: acme*pagamentos
    justificativa: Falso positivo confirmado; triado no ticket LOJA-123.
    criado: 2026-12-01
    expira: 2027-02-15
```

Regras:

- o waiver entra num **PR só dele**, antes do código (`GOV008` se vier junto);
- vale no máximo o prazo da org (90 dias, em geral);
- **nunca** dispensa segredo no código nem vulnerabilidade CRITICAL;
- arquivos de ignorar da ferramenta (`.semgrepignore`, `.trivyignore`, `.gitleaks*`) **não
  valem**: só o waiver.

Hoje podem ser dispensados os gates `test`, `sast`, `vulnerability` (HIGH), `sca` e `sbom`.
Passo a passo em [Pedir um waiver](https://ever-sandbox.github.io/hermes-docs/guias/waivers/).

## Segredo no código

`SEC001` não se dispensa. Tire o segredo do código e **revogue a credencial**: depois do push, ela
já vazou, mesmo que você apague o commit. Veja
[Segredo vazado](https://ever-sandbox.github.io/hermes-docs/operacao/segredo-vazado/).
