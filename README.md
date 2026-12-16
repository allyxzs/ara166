# ARA 166 — Pensamento Crítico

![Demonstração do ARA 166](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo: lupa vermelha sobre linhas de uma afirmação">

**Lupa sobre a afirmação — falácia, evidência, veredito, sem sair da sua máquina.**

O ARA 166 é um agente local de pensamento crítico: aponta sinais de
falácias lógicas num texto, avalia a evidência por um checklist de
checagem de fatos (nota 0–100) e treina o olhar com um quiz de
identificar falácia. Python, só biblioteca padrão, zero dependências,
nada é enviado para nuvem nenhuma.

> **Ressalva honesta:** o detector é **heurístico** (palavras-gatilho).
> Sinal não é prova de falácia, e ausência de sinal não prova que a
> afirmação está certa. Use como ponto de partida e confira sempre a
> fonte original antes de compartilhar.

## O que ele faz

- **Catálogo de 12 falácias** — ad hominem, espantalho, falsa
  dicotomia, apelo à autoridade, à popularidade e à emoção, declive
  escorregadio, causa falsa, generalização apressada, petição de
  princípio, falso equilíbrio e apelo à ignorância; cada uma com
  descrição, exemplo e **como responder**.
- **Detector heurístico** — palavras-gatilho no texto da afirmação →
  falácias prováveis com score 0–100 e os sinais encontrados.
- **Checklist de checagem de fatos** — fonte identificável (20),
  fonte primária (15), data (10), corroboração por fontes
  independentes (20), dados verificáveis (15), autor da área (10) e
  sem conflito de interesse (10) → **nota 0–100, veredito e o que
  falta**.
- **Quiz determinístico** — 6 afirmações para identificar a falácia,
  com correção e explicação.
- **Interface web** — dashboard escuro grafite, vidro/glass, neon
  vermelho pontual, lupa sobre o cartão da afirmação, pílulas de
  navegação e números grandes, só em `127.0.0.1:1660`.

## Demonstração (valores conferidos)

```console
$ ./bin/ara166 demo
```

A demo (dados fictícios fixos, referência 2026-12-16) analisa 3
afirmações: **2 com sinais de falácia** e nota média de evidência
**43,3/100**. Em detalhe:

| Afirmação | Falácias prováveis (score) | Evidência |
|---|---|---|
| "Ou você está com a gente, ou está contra a gente. Todo mundo está comprando…" | apelo à popularidade 55, falsa dicotomia 55 | **0/100** — insuficiente |
| "Segundo o instituto, com dados verificáveis e método publicado, o índice caiu 4%…" | nenhuma | **100/100** — bem sustentada |
| "Ninguém provou que não funciona, então funciona. Pense nas crianças!" | apelo à emoção 55, apelo à ignorância 55 | **30/100** — fracamente sustentada |

![Interface: lupa vermelha sobre o cartão da afirmação, checklist ao lado](assets/print.png)

![Gráfico da demo: evidência × risco por afirmação](assets/grafico.svg)

## Como rodar

Pré-requisito: Python 3.10+. Sem dependências externas.

```bash
./bin/ara166 demo                                # demonstração offline
./bin/ara166 analisar exemplo/afirmacoes.json    # suas afirmações + checklist
./bin/ara166 falacias                            # catálogo completo
./bin/ara166 quiz                                # perguntas do quiz
./bin/ara166 quiz ad_hominem,falsa_dicotomia,apelo_popularidade,causa_falsa,declive_escorregadio,apelo_ignorancia
./bin/ara166 grafico                             # regenera assets/grafico.svg
./bin/ara166 serve                               # http://127.0.0.1:1660
./bin/ara166 --version
```

O arquivo de entrada do `analisar` é JSON:
`{"afirmacoes": [{"texto": "...", "evidencia": {"fonte_identificavel": true, "corroboracao": 2, ...}}]}`
— `corroboracao` é o número de fontes independentes (10 pontos cada,
teto 20); os demais critérios são booleanos. Veja
`exemplo/afirmacoes.json`.

## API JSON (local)

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara166", "porta": 1660}` |
| `GET /api/demo` | a demonstração determinística |
| `GET /api/catalogo` | as 12 falácias |
| `GET /api/quiz` | as 6 perguntas do quiz |
| `POST /api/analisar` | `{"texto": "...", "evidencia": {...}}` ou `{"afirmacoes": [...]}` |
| `POST /api/quiz` | `{"respostas": ["ad_hominem", ...]}` → acertos e explicações |

## Testes

```bash
make test    # unittest: núcleo, demo/gráfico determinísticos, servidor
make check   # testes + demo + exemplo + gráfico byte a byte (diff)
```

## Privacidade

Tudo roda na sua máquina: servidor só em `127.0.0.1`, sem rede
externa, sem CDN, sem telemetria, sem conta. As afirmações que você
cola nunca saem do computador.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
