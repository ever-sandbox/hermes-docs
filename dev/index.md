# Hermes para desenvolvedores

Este site é para quem **escreve código num monorepo de produto** que usa o Hermes. Ele explica só o
que você precisa no dia a dia: como o seu repositório é organizado, o que é construído, o que é
verificado e o que fazer quando algo fica vermelho.

Com pressa? O [Hermes em 10 minutos]({hermes_site}/guia-rapido/) é uma página só, para ler de uma vez
e sair sabendo o processo e os conceitos.

Configurar a org, criar os Apps ou operar a plataforma está na
[documentação completa](../). Você não precisa dela para
trabalhar.

## O Hermes em um minuto

O Hermes leva o seu código do pull request até produção. Ele roda dentro do GitHub
Actions e faz sozinho a parte repetitiva:

- descobre **o que mudou** no monorepo e testa só isso;
- constrói **uma imagem por target** (cada parte do monorepo que vira imagem: uma API, um front-end, um worker), uma única vez;
- passa a mesma imagem por `dev`, `homolog` e `prod`, sempre por **pull requests**;
- calcula a **versão** de cada target a partir do título dos PRs;
- cria a **tag** e o **Release** quando a versão chega a produção.

Você não escreve pipeline. O workflow do repositório tem poucas linhas e chama o Hermes.

```mermaid
flowchart LR
    V["Você<br/>abre o PR"] --> C["Hermes CI<br/>testa o que mudou"]
    C --> M["Merge<br/>na main"]
    M --> B["Hermes<br/>constrói a imagem"]
    B --> D["dev"]
    D --> H["homolog"]
    H --> P["prod"]

    classDef voce fill:#dbeafe,stroke:#1d4ed8,color:#0b1b3a
    classDef hermes fill:#dcfce7,stroke:#15803d,color:#052e16
    classDef amb fill:#fef3c7,stroke:#b45309,color:#3b1d02
    class V,M voce
    class C,B hermes
    class D,H,P amb
```

## O que é seu e o que é do Hermes

| Você faz | O Hermes faz sozinho |
|---|---|
| Escreve o código e os testes do seu target | Descobre os targets do monorepo |
| Abre o PR com um título no padrão | Testa e verifica só o que o PR afetou |
| Corrige o que o `Hermes CI` apontar | Constrói a imagem e reaproveita a que já existe |
| Faz o merge | Abre os PRs de promoção entre ambientes |
| Revisa e aprova PRs de colegas | Calcula a versão, cria tag e Release |

Quem aprova `homolog` e `prod` são pessoas do time (QA e aprovadores), nunca quem fez a mudança.

## Por onde começar

1. [Seu monorepo](monorepo.md): produtos, targets, bibliotecas e o ID de cada um.
2. [Seu dia a dia](dia-a-dia.md): branch, título do PR e merge.
3. [O que é construído](build.md): o que roda no PR e como a imagem nasce.
4. [Gates](gates.md): o que é verificado e o que bloqueia.
5. [Do merge à produção](ate-producao.md): ambientes, versões e Releases.
6. [Hermes CI vermelho](ci-vermelho.md): os problemas mais comuns e o que fazer.

Palavra nova? Veja o [glossário](glossario.md).
