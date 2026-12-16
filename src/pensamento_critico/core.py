"""Núcleo do ARA 166 — Pensamento Crítico.

Catálogo de falácias, detector heurístico por palavras-gatilho,
avaliador de evidência (checklist 0–100) e quiz determinístico.
Só biblioteca padrão; nada sai da máquina. O detector é heurístico:
aponta sinais para investigar, não prova que há falácia.
"""
import re
import unicodedata

VERSAO = "1.0.0"
DATA_REFERENCIA = "2026-12-16"


class ErroAnalise(ValueError):
    pass


# id, nome, descrição, exemplo, como responder, gatilhos (frases)
_F = [
    ("ad_hominem", "Ad hominem (ataque à pessoa)",
     "Ataca quem fala em vez de responder ao argumento.",
     "Não acredite nela: ela nem terminou a faculdade.",
     "Peça para voltarem à afirmação: 'o que torna o dado errado?'",
     ["não acredite", "ele nem", "ela nem", "esse idiota", "só fala isso porque", "quem é você para"]),
    ("espantalho", "Espantalho",
     "Distorce a posição do outro para derrubar uma versão mais fraca.",
     "Então você quer proibir todos os carros para sempre?",
     "Reafirme sua posição original e peça resposta a ela, não à caricatura.",
     ["então você quer", "ou seja, você acha que", "vocês querem acabar com"]),
    ("falsa_dicotomia", "Falsa dicotomia",
     "Apresenta só duas opções quando existem alternativas.",
     "Ou você está com a gente, ou está contra a gente.",
     "Liste a terceira (e a quarta) opção que ficou de fora.",
     ["ou você está", "ou é isso ou", "só há duas opções", "quem não apoia"]),
    ("apelo_autoridade", "Apelo à autoridade",
     "Trata a palavra de uma figura famosa como prova, sem evidência.",
     "Um ator famoso garantiu que funciona, então é verdade.",
     "Pergunte pela evidência por trás da autoridade e se ela é da área.",
     ["um famoso garantiu", "o especialista garantiu", "doutor disse que é verdade", "celebridade usa"]),
    ("apelo_popularidade", "Apelo à popularidade",
     "Assume que algo é verdade porque muita gente acredita ou compra.",
     "Todo mundo está comprando, logo é o melhor produto.",
     "Popularidade mede alcance, não verdade: peça dados comparativos.",
     ["todo mundo está", "todo mundo sabe", "milhões de pessoas", "o mais vendido, logo"]),
    ("declive_escorregadio", "Declive escorregadio",
     "Prevê uma cadeia de desastres sem mostrar cada passo.",
     "Se liberar isso hoje, amanhã vão liberar tudo e o país acaba.",
     "Exija a ligação causal de cada passo da cadeia.",
     ["amanhã vão", "vai acabar com o país", "é o primeiro passo para", "depois vão querer"]),
    ("causa_falsa", "Causa falsa (post hoc)",
     "Conclui que A causou B só porque B veio depois de A.",
     "Choveu depois que troquei o pneu; o pneu novo traz chuva.",
     "Correlação no tempo não é causa: procure mecanismo e controle.",
     ["depois que", "desde que comecei", "foi só eu", "logo depois disso"]),
    ("generalizacao_apressada", "Generalização apressada",
     "Tira regra geral de um ou dois casos isolados.",
     "Conheci dois motoristas ruins daquela cidade; lá ninguém dirige bem.",
     "Pergunte o tamanho da amostra e se ela representa o todo.",
     ["ninguém lá", "todos eles são", "sempre fazem isso", "conheci dois"]),
    ("apelo_emocao", "Apelo à emoção",
     "Usa medo, pena ou raiva no lugar de evidência.",
     "Pense nas crianças! Se não aprovar agora, será uma tragédia.",
     "Reconheça a emoção e volte aos números e às alternativas.",
     ["pense nas crianças", "será uma tragédia", "você não tem coração", "tenha medo"]),
    ("peticao_principio", "Petição de princípio (circular)",
     "Usa a própria conclusão como se fosse a prova dela.",
     "É verdade porque está escrito que é verdade.",
     "Peça uma evidência independente da própria afirmação.",
     ["porque está escrito", "é óbvio que é verdade", "todo mundo sabe que é verdade"]),
    ("falso_equilibrio", "Falso equilíbrio",
     "Dá o mesmo peso a um consenso sólido e a uma opinião isolada.",
     "Um estudo diz X, um blog diz o contrário: ninguém sabe nada.",
     "Pese quantidade e qualidade das evidências de cada lado.",
     ["ninguém sabe nada", "os dois lados têm", "um diz uma coisa, outro diz"]),
    ("apelo_ignorancia", "Apelo à ignorância",
     "Trata ausência de prova contra como prova a favor.",
     "Ninguém provou que não funciona, então funciona.",
     "Quem afirma é que precisa apresentar a evidência.",
     ["ninguém provou que não", "não há prova contra", "se não provaram o contrário"]),
]

CATALOGO = [
    {"id": i, "nome": n, "descricao": d, "exemplo": e, "como_responder": r,
     "gatilhos": list(g)}
    for (i, n, d, e, r, g) in _F
]
_POR_ID = {f["id"]: f for f in CATALOGO}


def catalogo():
    return [dict(f) for f in CATALOGO]


def _normalizar(texto):
    t = unicodedata.normalize("NFKD", str(texto).lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def detectar(texto):
    """Heurística: palavras-gatilho → falácias prováveis + score 0–100."""
    if not str(texto).strip():
        raise ErroAnalise("informe o texto da afirmação")
    alvo = _normalizar(texto)
    achados = []
    for f in CATALOGO:
        sinais = [g for g in f["gatilhos"] if _normalizar(g) in alvo]
        if sinais:
            score = min(100, 45 + 25 * (len(sinais) - 1) + 10)
            achados.append({
                "id": f["id"], "nome": f["nome"], "score": score,
                "sinais": sinais, "descricao": f["descricao"],
                "como_responder": f["como_responder"],
            })
    achados.sort(key=lambda a: (-a["score"], a["id"]))
    return {
        "texto": str(texto),
        "falacias_provaveis": achados,
        "risco": (achados[0]["score"] if achados else 0),
        "leitura": ("sinais encontrados — investigue antes de compartilhar"
                    if achados else
                    "nenhum gatilho conhecido; isso não prova que está certo"),
    }


# critério: (chave, rótulo, peso)
CRITERIOS = [
    ("fonte_identificavel", "Fonte identificável (quem publicou)", 20),
    ("fonte_primaria", "Fonte primária (documento/dado original)", 15),
    ("data_publicacao", "Data de publicação conhecida e atual", 10),
    ("corroboracao", "Corroboração por fontes independentes", 20),
    ("dados_verificaveis", "Dados verificáveis citados (números, método)", 15),
    ("autor_da_area", "Autor é da área do assunto", 10),
    ("sem_conflito_interesse", "Sem conflito de interesse aparente", 10),
]


def avaliar_evidencia(evidencia):
    """Checklist de checagem → nota 0–100 e veredito.

    `corroboracao` aceita inteiro (nº de fontes independentes, 10 pts
    cada até o peso) ou booleano. Demais critérios são booleanos.
    """
    if not isinstance(evidencia, dict):
        raise ErroAnalise("evidência deve ser um objeto com o checklist")
    detalhe, faltando, nota = [], [], 0
    for chave, rotulo, peso in CRITERIOS:
        valor = evidencia.get(chave, False)
        if chave == "corroboracao" and isinstance(valor, (int, float)) \
                and not isinstance(valor, bool):
            pontos = max(0, min(peso, int(valor) * 10))
        else:
            pontos = peso if valor else 0
        nota += pontos
        detalhe.append({"criterio": chave, "rotulo": rotulo,
                        "peso": peso, "pontos": pontos})
        if pontos < peso:
            faltando.append(rotulo)
    if nota >= 75:
        veredito = "bem sustentada"
    elif nota >= 50:
        veredito = "parcialmente sustentada"
    elif nota >= 25:
        veredito = "fracamente sustentada"
    else:
        veredito = "insuficiente — não compartilhe ainda"
    return {"nota": nota, "veredito": veredito, "detalhe": detalhe,
            "faltando": faltando}


_QUIZ_IDS = ["ad_hominem", "falsa_dicotomia", "apelo_popularidade",
             "causa_falsa", "declive_escorregadio", "apelo_ignorancia"]


def quiz():
    """Quiz determinístico: mesma ordem e opções sempre."""
    perguntas = []
    for idx, fid in enumerate(_QUIZ_IDS):
        f = _POR_ID[fid]
        # distratores determinísticos: vizinhos no catálogo
        pos = [c["id"] for c in CATALOGO].index(fid)
        distratores = [CATALOGO[(pos + d) % len(CATALOGO)]["id"] for d in (3, 6)]
        opcoes = distratores[:]
        opcoes.insert(idx % 3, fid)
        perguntas.append({
            "afirmacao": f["exemplo"],
            "opcoes": [{"id": o, "nome": _POR_ID[o]["nome"]} for o in opcoes],
            "correta": fid,
            "explicacao": f["descricao"] + " " + f["como_responder"],
        })
    return {"perguntas": perguntas, "total": len(perguntas)}


def corrigir_quiz(respostas):
    if not isinstance(respostas, list):
        raise ErroAnalise("respostas deve ser uma lista de ids de falácia")
    perguntas = quiz()["perguntas"]
    detalhe, acertos = [], 0
    for i, p in enumerate(perguntas):
        dada = respostas[i] if i < len(respostas) else None
        ok = dada == p["correta"]
        acertos += 1 if ok else 0
        detalhe.append({"afirmacao": p["afirmacao"], "resposta": dada,
                        "correta": p["correta"], "acertou": ok,
                        "explicacao": p["explicacao"]})
    return {"acertos": acertos, "total": len(perguntas),
            "percentual": round(100 * acertos / len(perguntas)),
            "detalhe": detalhe}


def analisar(entrada):
    """Entrada: {"afirmacoes": [{"texto":..., "evidencia": {...}}, ...]}
    ou lista direta. Evidência é opcional por afirmação."""
    if isinstance(entrada, dict):
        itens = entrada.get("afirmacoes")
        if itens is None and entrada.get("texto"):
            itens = [entrada]
    else:
        itens = entrada
    if not isinstance(itens, list) or not itens:
        raise ErroAnalise("informe 'afirmacoes' (lista) ou 'texto'")
    resultados = []
    for item in itens:
        if not isinstance(item, dict) or not str(item.get("texto", "")).strip():
            raise ErroAnalise("cada afirmação precisa de 'texto'")
        r = detectar(item["texto"])
        if item.get("evidencia") is not None:
            r["evidencia"] = avaliar_evidencia(item["evidencia"])
        resultados.append(r)
    notas = [r["evidencia"]["nota"] for r in resultados if "evidencia" in r]
    com_sinal = sum(1 for r in resultados if r["falacias_provaveis"])
    return {
        "data_referencia": DATA_REFERENCIA,
        "total_afirmacoes": len(resultados),
        "com_sinais_de_falacia": com_sinal,
        "nota_media_evidencia": (round(sum(notas) / len(notas), 1) if notas else None),
        "resultados": resultados,
        "ressalva": "detector heurístico local: sinal não é prova; confira a fonte original",
    }


def demo():
    entrada = {"afirmacoes": [
        {"texto": "Ou você está com a gente, ou está contra a gente. Todo mundo está comprando essa ideia!",
         "evidencia": {"fonte_identificavel": False, "corroboracao": 0}},
        {"texto": "Segundo o instituto, com dados verificáveis e método publicado, o índice caiu 4% em 2026.",
         "evidencia": {"fonte_identificavel": True, "fonte_primaria": True,
                       "data_publicacao": True, "corroboracao": 2,
                       "dados_verificaveis": True, "autor_da_area": True,
                       "sem_conflito_interesse": True}},
        {"texto": "Ninguém provou que não funciona, então funciona. Pense nas crianças!",
         "evidencia": {"fonte_identificavel": True, "corroboracao": 1}},
    ]}
    r = analisar(entrada)
    r["quiz"] = {"total_perguntas": quiz()["total"],
                 "exemplo_pergunta": quiz()["perguntas"][0]["afirmacao"]}
    r["catalogo_total"] = len(CATALOGO)
    return r


def grafico_svg():
    """Barras determinísticas: nota de evidência × risco da demo."""
    d = demo()
    linhas = []
    for i, r in enumerate(d["resultados"]):
        nota = r["evidencia"]["nota"]
        risco = r["risco"]
        y = 120 + i * 110
        linhas.append(
            f'<text x="48" y="{y}" fill="#e8e6e3" font-size="17" '
            f'font-family="sans-serif">Afirmação {i + 1}</text>'
            f'<rect x="48" y="{y + 12}" width="{nota * 6}" height="22" rx="11" fill="#ff3b4e"/>'
            f'<text x="{60 + nota * 6}" y="{y + 29}" fill="#ffb3ba" font-size="15" '
            f'font-family="sans-serif">evidência {nota}/100</text>'
            f'<rect x="48" y="{y + 44}" width="{risco * 6}" height="22" rx="11" fill="#5b6472"/>'
            f'<text x="{60 + risco * 6}" y="{y + 61}" fill="#c9ced8" font-size="15" '
            f'font-family="sans-serif">risco de falácia {risco}/100</text>')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" '
        'viewBox="0 0 900 520">'
        '<rect width="900" height="520" fill="#14161a"/>'
        '<text x="48" y="58" fill="#ffffff" font-size="30" font-weight="bold" '
        'font-family="sans-serif">ARA 166 — evidência × risco (demo)</text>'
        '<text x="48" y="88" fill="#9aa3b2" font-size="15" '
        'font-family="sans-serif">dados fictícios fixos · referência 2026-12-16 · '
        'detector heurístico, sinal não é prova</text>'
        + "".join(linhas) + "</svg>\n")
