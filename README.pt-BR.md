<p align="center"><img src="assets/demo.gif" alt="ARA 1810 demo" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="ARA 1810 logo" width="120"></p>

# ARA 1810 — Planejador de Conexões de Voo

**Arcos de conexão para cada escala: tempo útil, troca de terminal e risco — só na sua máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1810/actions/workflows/ci.yml/badge.svg)

## O que faz

O ARA 1810 confere cada conexão de voo: minutos de escala (com pernoite) menos o que a conexão realmente precisa — tempo mínimo mais folgas para troca de terminal, imigração e redespacho em bilhete separado — gerando folga, faixa de risco, pontuação e próximos passos.

- Cartões em arco de conexão com folga e faixa de risco por conexão
- Folgas para troca de terminal (+20m), imigração (+35m), redespacho (+30m)
- Escalas com pernoite, resumo da conexão mais apertada e recomendações
- Interface trilíngue EN (padrão) / PT / ES com preferência salva
- CLI + API JSON local, demo determinística offline, gráfico SVG do próprio código

## Interface

![ARA 1810](assets/print.png)

## Gráfico gerado pelo próprio código

![chart](assets/grafico.svg)

## Rodar localmente

Sem dependências externas. Só biblioteca padrão. (Python 3.10+, standard library only)

```bash
./bin/ara1810 demo
./bin/ara1810 check exemplo/conexoes.json
./bin/ara1810 grafico assets/grafico.svg
./bin/ara1810 serve   # http://127.0.0.1:18100
make check
```

## Demo determinística

```text
ARA 1810 — Flight Layover Planner (demo, 2026-12-18)
- C1 Lisbon LIS         08:10->10:40  layover  2h30m  needed  1h20m  buffer  +70m  ok          score 85  [international,checkedBag]
- C2 Madrid MAD         12:05->13:00  layover    55m  needed  1h05m  buffer  -10m  risky       score 45  [terminalChange]
- C3 Frankfurt FRA      15:20->18:50  layover  3h30m  needed  1h50m  buffer +100m  comfortable score 100  [international,separateTicket,checkedBag]
- C4 Amsterdam AMS      20:15->21:35  layover  1h20m  needed    45m  buffer  +35m  ok          score 68
- C5 Paris CDG          23:40->06:20  layover  6h40m  needed  1h40m  buffer +300m  comfortable score 100  [terminalChange,international,overnight]
5 connections · 1 risky · 0 tight · avg buffer 99m · tightest C2 (-10m) · warnings: risky_connection, separate_ticket
```

## Exemplo de entrada

Veja [`exemplo/`](exemplo/) — dados fictícios e fixos (data de referência 2026-12-18), totalmente offline. Conexões têm `arrive`/`depart` (HH:MM) e marcações `terminalChange`, `international`, `separateTicket`, `checkedBag`; `minConnectMinutes` define a base.

## API local

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"agente":"ara1810","porta":18100}` |
| GET | `/api/demo` | resumo determinístico da demo |
| POST | `/api/check` | conferir conexões `{connections:[...], minConnectMinutes}` |

## Testes

```bash
make test
make check   # testes + diff do gráfico byte a byte + demo + exemplo
```

## Privacidade

Roda só em `127.0.0.1`, offline, sem telemetria, sem CDN e sem nuvem. Seus dados nunca saem da sua máquina. A interface é trilíngue (EN padrão, PT, ES) com a preferência salva em `localStorage`.

## Limites honestos

É um planejador local sobre horários e marcações que você fornece, com folgas ilustrativas. **Não** tem status de voo ao vivo, filas de aeroporto nem regras de companhias, e não substitui a orientação da sua companhia aérea ou do aeroporto — confirme sempre o tempo mínimo de conexão com a transportadora. As conexões da demo são fictícias.

## Licença

MIT © 2026 allyxzs. See [LICENSE](LICENSE).
