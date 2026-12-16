import argparse
import json
import sys
from pathlib import Path

from . import core
from .server import servir

AJUDA = """ARA 166 Pensamento Crítico — falácias, evidências e checagem de fatos.

Uso: ara166 <comando> [opções]

Comandos:
  demo                          demonstração offline (dados fictícios fixos)
  analisar ARQUIVO.json         analisa afirmações + checklist de evidência
  falacias                      catálogo completo de falácias
  quiz [id,id,...]              quiz de identificar falácia (sem ids: mostra perguntas)
  grafico [ARQUIVO]             gera assets/grafico.svg (ou o caminho dado)
  serve [--porta N]             interface web em 127.0.0.1:1660
  --version / --help

Detector heurístico local: sinal não é prova. Nada sai da máquina.
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "version"):
        print(f"ara166 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f"ara166 {comando}")
    try:
        if comando == "demo":
            print(json.dumps(core.demo(), ensure_ascii=False, indent=2))
        elif comando == "analisar":
            p.add_argument("arquivo")
            a = p.parse_args(resto)
            entrada = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
            print(json.dumps(core.analisar(entrada), ensure_ascii=False, indent=2))
        elif comando == "falacias":
            print(json.dumps({"falacias": core.catalogo()},
                             ensure_ascii=False, indent=2))
        elif comando == "quiz":
            p.add_argument("respostas", nargs="?")
            a = p.parse_args(resto)
            if a.respostas:
                ids = [s.strip() for s in a.respostas.split(",") if s.strip()]
                print(json.dumps(core.corrigir_quiz(ids),
                                 ensure_ascii=False, indent=2))
            else:
                print(json.dumps(core.quiz(), ensure_ascii=False, indent=2))
        elif comando == "grafico":
            p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
            a = p.parse_args(resto)
            destino = Path(a.arquivo)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(core.grafico_svg(), encoding="utf-8")
            print(f"gráfico em {destino}")
        elif comando == "serve":
            p.add_argument("--porta", type=int, default=1660)
            a = p.parse_args(resto)
            servir(a.porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (core.ErroAnalise, OSError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
