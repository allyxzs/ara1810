<p align="center"><img src="assets/demo.gif" alt="ARA 1810 demo" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="ARA 1810 logo" width="120"></p>

# ARA 1810 — Planificador de Escalas de Vuelo

**Arcos de conexión para cada escala: tiempo útil, cambio de terminal y riesgo — solo en tu máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1810/actions/workflows/ci.yml/badge.svg)

## Qué hace

ARA 1810 revisa cada conexión de vuelo: minutos de escala (con pernocta) menos lo que la conexión realmente necesita — tiempo mínimo más márgenes por cambio de terminal, inmigración y nuevo despacho con billete separado — dando margen, banda de riesgo, puntuación y próximos pasos.

- Tarjetas en arco de conexión con margen y banda de riesgo por conexión
- Márgenes por cambio de terminal (+20m), inmigración (+35m), nuevo despacho (+30m)
- Escalas con pernocta, resumen de la conexión más ajustada y recomendaciones
- Interfaz trilingüe EN (por defecto) / PT / ES con preferencia guardada
- CLI + API JSON local, demo determinista sin conexión, gráfico SVG del propio código

## Interfaz

![ARA 1810](assets/print.png)

## Gráfico generado por el propio código

![chart](assets/grafico.svg)

## Ejecutar localmente

Sin dependencias externas. Solo biblioteca estándar. (Python 3.10+, standard library only)

```bash
./bin/ara1810 demo
./bin/ara1810 check exemplo/conexoes.json
./bin/ara1810 grafico assets/grafico.svg
./bin/ara1810 serve   # http://127.0.0.1:18100
make check
```

## Demo determinista

```text
ARA 1810 — Flight Layover Planner (demo, 2026-12-18)
- C1 Lisbon LIS         08:10->10:40  layover  2h30m  needed  1h20m  buffer  +70m  ok          score 85  [international,checkedBag]
- C2 Madrid MAD         12:05->13:00  layover    55m  needed  1h05m  buffer  -10m  risky       score 45  [terminalChange]
- C3 Frankfurt FRA      15:20->18:50  layover  3h30m  needed  1h50m  buffer +100m  comfortable score 100  [international,separateTicket,checkedBag]
- C4 Amsterdam AMS      20:15->21:35  layover  1h20m  needed    45m  buffer  +35m  ok          score 68
- C5 Paris CDG          23:40->06:20  layover  6h40m  needed  1h40m  buffer +300m  comfortable score 100  [terminalChange,international,overnight]
5 connections · 1 risky · 0 tight · avg buffer 99m · tightest C2 (-10m) · warnings: risky_connection, separate_ticket
```

## Ejemplo de entrada

Mira [`exemplo/`](exemplo/) — datos ficticios y fijos (fecha de referencia 2026-12-18), totalmente sin conexión. Las conexiones llevan `arrive`/`depart` (HH:MM) y marcas `terminalChange`, `international`, `separateTicket`, `checkedBag`; `minConnectMinutes` define la base.

## API local

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/health` | `{"ok":true,"agente":"ara1810","porta":18100}` |
| GET | `/api/demo` | resumen determinista de la demo |
| POST | `/api/check` | revisar conexiones `{connections:[...], minConnectMinutes}` |

## Pruebas

```bash
make test
make check   # pruebas + diff del gráfico byte a byte + demo + ejemplo
```

## Privacidad

Funciona solo en `127.0.0.1`, sin conexión, sin telemetría, sin CDN y sin nube. Tus datos nunca salen de tu máquina. La interfaz es trilingüe (EN por defecto, PT, ES) con la preferencia guardada en `localStorage`.

## Límites honestos

Es un planificador local sobre horarios y marcas que aportas, con márgenes ilustrativos. **No** tiene estado de vuelos en vivo, filas del aeropuerto ni reglas de aerolíneas, y no reemplaza la orientación de tu aerolínea o del aeropuerto — confirma siempre el tiempo mínimo de conexión con la compañía. Las conexiones de la demo son ficticias.

## Licencia

MIT © 2026 allyxzs. See [LICENSE](LICENSE).
