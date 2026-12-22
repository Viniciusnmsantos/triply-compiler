import operator
from tokens import OPERADORES_RELACIONAIS_SET
from semantic import separar_por_linha, buscar_simbolo, limpar_parenteses

MAX_ITERACOES = 10000
PRECEDENCIA = {"+": 1, "-": 1, "*": 2, "/": 2, "%": 2, "^": 3}

OPS_MAT = {
    "+": operator.add, "-": operator.sub, "*": operator.mul,
    "^": operator.pow, "/": operator.truediv, "%": operator.mod
}

OPS_REL = {
    ">": operator.gt, ">=": operator.ge, "<": operator.lt,
    "<=": operator.le, "==": operator.eq, "!=": operator.ne
}


def atualizar_na_memoria(nome, valor, escopos):
    for escopo in reversed(escopos):
        if nome in escopo:
            escopo[nome] = valor
            return
    escopos[-1][nome] = valor


def obter_valor(token, escopos):
    t, v = token["tipo"], token["valor"]
    if t == "TK_NUM_INT": return int(v)
    if t == "TK_NUM_FLOAT": return float(v)
    if t == "TK_VALOR_STRING": return v.strip('"')
    if t == "TK_VALOR_CHAR": return v.strip("'")
    if t == "TK_ID": return buscar_simbolo(v, escopos)
    return None


def _aplicar_operacao(esq, op, dir_val):
    if esq is None or dir_val is None or (op in ("/", "%") and dir_val == 0):
        return None
    return OPS_MAT[op](esq, dir_val) if op in OPS_MAT else None


def avaliar_expressao(tokens_expr, escopos):
    if not tokens_expr:
        return None

    if len(tokens_expr) == 1:
        return obter_valor(tokens_expr[0], escopos)

    valores, ops = [], []

    def processar_topo():
        if len(valores) >= 2 and ops:
            d, e = valores.pop(), valores.pop()
            valores.append(_aplicar_operacao(e, ops.pop(), d))

    for token in tokens_expr:
        tipo, valor = token["tipo"], token["valor"]
        if tipo == "TK_ABRE_PARENTESES":
            ops.append("(")
        elif tipo == "TK_FECHA_PARENTESES":
            while ops and ops[-1] != "(":
                processar_topo()
            if ops:
                ops.pop()
        elif valor in PRECEDENCIA:
            while ops and ops[-1] in PRECEDENCIA and (
                (valor != "^" and PRECEDENCIA[ops[-1]] >= PRECEDENCIA[valor]) or
                (valor == "^" and PRECEDENCIA[ops[-1]] > PRECEDENCIA[valor])
            ):
                processar_topo()
            ops.append(valor)
        else:
            valores.append(obter_valor(token, escopos))

    while ops:
        processar_topo()
    return valores[0] if valores else None


def avaliar_condicao(tokens_condicao, escopos):
    tokens_condicao = limpar_parenteses(tokens_condicao)
    if not tokens_condicao:
        return False

    partes, conectivos, atual = [], [], []
    for t in tokens_condicao:
        if t["tipo"] in ("TK_AND", "TK_OR"):
            partes.append(atual)
            conectivos.append(t["valor"])
            atual = []
        else:
            atual.append(t)
    if atual:
        partes.append(atual)

    resultados = []

    for sub in partes:
        sub = limpar_parenteses(sub)
        negar = False
        while sub and sub[0]["tipo"] == "TK_NOT":
            negar = not negar
            sub = sub[1:]

        idx = next((i for i, t in enumerate(sub) if t["tipo"] in OPERADORES_RELACIONAIS_SET), None)
        if idx is None:
            return False

        esq = avaliar_expressao(sub[:idx], escopos)
        dir_val = avaliar_expressao(sub[idx + 1:], escopos)
        op = sub[idx]["valor"]

        try:
            res = OPS_REL[op](esq, dir_val) if (esq is not None and dir_val is not None) else False
        except TypeError:
            res = False

        resultados.append(not res if negar else res)

    grupos_or, atual_and = [], resultados[0]
    for i, con in enumerate(conectivos):
        if con == "and":
            atual_and = atual_and and resultados[i + 1]
        else:
            grupos_or.append(atual_and)
            atual_and = resultados[i + 1]
    grupos_or.append(atual_and)

    return any(grupos_or)


def encontrar_fim_bloco(linhas, indice_inicio, ignorar_primeira_fecha=False):
    contador = 0
    for idx in range(indice_inicio, len(linhas)):
        for t in linhas[idx]:
            if ignorar_primeira_fecha and idx == indice_inicio and t["tipo"] == "TK_FECHA_CHAVES":
                continue
            if t["tipo"] == "TK_ABRE_CHAVES":
                contador += 1
            elif t["tipo"] == "TK_FECHA_CHAVES":
                contador -= 1
                if contador == 0:
                    return idx
    return indice_inicio


def executar_linhas(linhas, escopos, saida):
    indice, retorno = 0, None

    while indice < len(linhas):
        linha_tokens = linhas[indice]
        primeiro = linha_tokens[0]
        tipo_p = primeiro["tipo"]

        if tipo_p == "TK_COMENTARIO":
            indice += 1
            continue

        if tipo_p in ("TK_INT", "TK_FLOAT", "TK_DOUBLE", "TK_STRING", "TK_CHAR"):
            valor = avaliar_expressao(linha_tokens[3:], escopos)
            if tipo_p == "TK_INT" and isinstance(valor, float):
                valor = int(valor)
            escopos[-1][linha_tokens[1]["valor"]] = valor

        elif tipo_p == "TK_ID":
            nome, op = primeiro["valor"], linha_tokens[1]["valor"]
            valor = avaliar_expressao(linha_tokens[2:], escopos)
            atual = buscar_simbolo(nome, escopos)

            if valor is not None:
                if op == "=":
                    atualizar_na_memoria(nome, int(valor) if isinstance(atual, int) and isinstance(valor, float) else valor, escopos)
                elif op == "+=" and atual is not None:
                    atualizar_na_memoria(nome, atual + valor, escopos)
                elif op == "-=" and atual is not None:
                    atualizar_na_memoria(nome, atual - valor, escopos)

        elif tipo_p == "TK_PRINT":
            saida.append(str(avaliar_expressao(limpar_parenteses(linha_tokens[1:]), escopos)))

        elif tipo_p == "TK_RETURN":
            return escopos, saida, avaliar_expressao(linha_tokens[1:], escopos)

        elif tipo_p == "TK_IF":
            pos = [t["tipo"] for t in linha_tokens].index("TK_ABRE_CHAVES")
            fim_bloco = encontrar_fim_bloco(linhas, indice)
            executou_if = False

            if avaliar_condicao(linha_tokens[1:pos], escopos):
                _, saida, retorno = executar_linhas(linhas[indice + 1:fim_bloco], escopos + [{}], saida)
                executou_if = True
                if retorno is not None:
                    return escopos, saida, retorno

            tem_else_mesma_linha = any(t["tipo"] == "TK_ELSE" for t in linhas[fim_bloco])
            tem_else_prox_linha = (fim_bloco + 1 < len(linhas) and linhas[fim_bloco + 1][0]["tipo"] == "TK_ELSE")

            if tem_else_mesma_linha or tem_else_prox_linha:
                inicio_else = fim_bloco if tem_else_mesma_linha else fim_bloco + 1
                fim_else = encontrar_fim_bloco(linhas, inicio_else, ignorar_primeira_fecha=tem_else_mesma_linha)
                if not executou_if:
                    _, saida, retorno = executar_linhas(linhas[inicio_else + 1:fim_else], escopos + [{}], saida)
                    if retorno is not None:
                        return escopos, saida, retorno
                indice = fim_else
            else:
                indice = fim_bloco

        elif tipo_p == "TK_WHILE":
            pos = [t["tipo"] for t in linha_tokens].index("TK_ABRE_CHAVES")
            fim_bloco = encontrar_fim_bloco(linhas, indice)
            bloco = linhas[indice + 1:fim_bloco]
            iteracoes = 0

            while avaliar_condicao(linha_tokens[1:pos], escopos):
                iteracoes += 1
                if iteracoes > MAX_ITERACOES:
                    saida.append(f"[AVISO] Loop 'while' interrompido após {MAX_ITERACOES} iterações (proteção contra loop infinito).")
                    break
                _, saida, retorno = executar_linhas(bloco, escopos + [{}], saida)
                if retorno is not None:
                    return escopos, saida, retorno

            indice = fim_bloco

        indice += 1

    return escopos, saida, retorno


def emular_codigo(tokens):
    escopos, saida, retorno = executar_linhas(separar_por_linha(tokens), [{}], [])
    return escopos[0], saida, retorno


def salvar_emulacao(memoria, saida, retorno, nome_arquivo="emulacao_saida.txt"):
    with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write("Saída do programa:\n" + "\n".join(saida) + "\n\nMemória final:\n")
        for nome, valor in memoria.items():
            arquivo.write(f"{nome} = {valor}\n")
        arquivo.write(f"\nRetorno:\n{retorno}\n")
