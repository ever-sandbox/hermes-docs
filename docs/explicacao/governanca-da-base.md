# Governança lida da base

## O problema

Se o CI lê a configuração do head do PR, o próprio PR pode afrouxar o gate que o avalia: baixar o
nível de segurança, desligar um check ou adicionar um waiver para si mesmo, tudo junto com o
código que precisava disso.

## A decisão

Em PRs, o `hermes.yml`, o `.hermes/waivers.yml` e a política vêm do commit **base**. O head só
fornece o diff e é comparado contra a base:

| O PR tenta... | Resultado |
|---|---|
| Baixar `seguranca.nivel` ou `seguranca.modo` | `GOV009`, bloqueado |
| Adicionar um waiver junto com outras mudanças | `GOV008`, bloqueado |
| Ficar abaixo do piso da org | `POL001`, o piso continua valendo |

A política da org vem do `hermes-org.yml` do repositório `<org>/.github`, que nenhum PR do
repositório consegue mudar.

## Consequências

- **Mudar a governança exige um PR próprio, mergeado antes.** Por exemplo: para subir o smoke de
  um target ou mudar os aprovadores de produção, faça um PR só com o `hermes.yml`.
- **Waivers entram sozinhos**, revisados, antes do código que precisa deles.
- **Adoção é a exceção:** quando a base ainda não tem `hermes.yml`, vale o do head, e o Hermes
  avisa com `GOV001` (info).
- O mesmo vale localmente: `hermes plan --base REV` lê a configuração de `REV`.

ADRs: [0003](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0003-governanca-da-base.md)
e [0004](https://github.com/ever-sandbox/hermes-engine/blob/main/docs/adr/0004-so-endurece.md).
