"""CLI of ARA 1810 Flight Layover Planner.

  bin/ara1810 demo [--json] [--lang en|pt|es]
  bin/ara1810 check exemplo/conexoes.json [--json]
  bin/ara1810 grafico [file.svg]
  bin/ara1810 serve
  bin/ara1810 --version
"""
import argparse
import json
import sys

from .core import check, chart_svg, demo
from .server import serve

TITLES = {
    "en": "ARA 1810 — Flight Layover Planner (demo, 2026-12-18)",
    "pt": "ARA 1810 — Planejador de Conexões de Voo (demo, 2026-12-18)",
    "es": "ARA 1810 — Planificador de Escalas de Vuelo (demo, 2026-12-18)",
}


def _fmt(m):
    h, r = divmod(m, 60)
    return f"{h}h{r:02d}m" if h else f"{r}m"


def show(result, lang="en"):
    print(TITLES.get(lang, TITLES["en"]))
    for c in result["connections"]:
        flags = ",".join(k for k in ("terminalChange", "international",
                                     "separateTicket", "checkedBag", "overnight") if c[k])
        print(f"- {c['id']} {c['airport']:<18} {c['arrive']}->{c['depart']}  "
              f"layover {_fmt(c['layoverMinutes']):>6}  needed {_fmt(c['requiredMinutes']):>6}  "
              f"buffer {c['bufferMinutes']:+4d}m  {c['band']:<11} score {c['score']}"
              + (f"  [{flags}]" if flags else ""))
    s = result["summary"]
    print(f"{s['count']} connections · {s['risky']} risky · {s['tight']} tight · "
          f"avg buffer {s['avgBufferMinutes']}m · tightest {s['tightestId']} "
          f"({s['minBufferMinutes']}m)"
          + (f" · warnings: {', '.join(s['warnings'])}" if s["warnings"] else " · no warnings"))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("--version", "version", "-v"):
        print("ara1810 1.0.0")
        return 0
    ap = argparse.ArgumentParser(prog="ara1810",
        description="ARA 1810 Flight Layover Planner — local and private.")
    ap.add_argument("cmd", nargs="?", default="demo",
                    choices=["demo", "check", "grafico", "serve", "help"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--lang", default="en", choices=["en", "pt", "es"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "help":
            ap.print_help()
        elif a.cmd == "demo":
            result = demo()
            print(json.dumps(result, indent=2, ensure_ascii=False)) if a.json else show(result, a.lang)
        elif a.cmd == "check":
            if not a.arg:
                print("usage: ara1810 check exemplo/conexoes.json", file=sys.stderr)
                return 2
            with open(a.arg, encoding="utf-8") as f:
                result = check(json.load(f))
            print(json.dumps(result, indent=2, ensure_ascii=False)) if a.json else show(result, a.lang)
        elif a.cmd == "grafico":
            svg = chart_svg()
            if a.arg:
                with open(a.arg, "w", encoding="utf-8") as f:
                    f.write(svg)
                print("wrote", a.arg)
            else:
                sys.stdout.write(svg)
        elif a.cmd == "serve":
            serve()
    except (ValueError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0
