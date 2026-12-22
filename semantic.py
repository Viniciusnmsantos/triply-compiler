from tokens import (
    TIPOS_DECLARACAO,
    OPERADORES_ARITMETICOS_SET as OPERADORES_ARITMETICOS,
    OPERADORES_RELACIONAIS_SET as OPERADORES_RELACIONAIS,
    OPERADORES_LOGICOS_SET as OPERADORES_LOGICOS,
)

REGRAS_ATRIBUICAO = {
    "int": ("int",),
    "float": ("int", "float"),
    "double": ("int", "float", "double"),
    "string": ("string",),
    "char": ("char",)
}

INICIOS_COMANDO = {
    "TK_INT", "TK_FLOAT", "TK_DOUBLE", "TK_STRING", "TK_CHAR",
    "TK_IF", "TK_WHILE", "TK_PRINT", "TK_RETURN", "TK_FECHA_CHAVES"
}


def eh_numerico(tipo):
    return tipo in ("int", "float", "double")


def limpar_parenteses(tokens):
    if tokens and tokens[0]["tipo"] == "TK_ABRE_PARENTESES":
        tokens = tokens[1:]
    if tokens and tokens[-1]["tipo"] == "TK_FECHA_PARENTESES":
        tokens = tokens[:-1]
    return tokens


def buscar_simbolo(nome, escopos):
    for escopo in reversed(escopos):
        if nome in escopo:
            return escopo[nome]
    return None


def separar_por_linha(tokens):
    comandos, grupo = [], []
    filtrados = [t for t in tokens if t["tipo"] != "TK_COMENTARIO"]

    for i, t in enumerate(filtrados):
        tipo = t["tipo"]
        prox = filtrados[i + 1] if i + 1 < len(filtrados) else None
        ultimo_tipo = grupo[-1]["tipo"] if grupo else None

        eh_atribuicao = (
            tipo == "TK_ID" and prox is not None
            and prox["tipo"] in ("TK_ATRIBUICAO", "TK_ATRIBUICAO_SOMA", "TK_ATRIBUICAO_SUBTRACAO")
            and ultimo_tipo not in TIPOS_DECLARACAO
        )

        if grupo and (tipo in INICIOS_COMANDO or eh_atribuicao):
            comandos.append(grupo)
            grupo = []

        grupo.append(t)

        if tipo == "TK_ABRE_CHAVES" or (tipo == "TK_FECHA_CHAVES" and (prox is None or prox["tipo"] != "TK_ELSE")):
            comandos.append(grupo)
            grupo = []

    if grupo:
        comandos.append(grupo)
    return comandos


def tipo_operando(token, escopos, erros):
    mapa_literais = {
        "TK_NUM_INT": "int", "TK_NUM_FLOAT": "float",
        "TK_VALOR_STRING": "string", "TK_VALOR_CHAR": "char"
    }
    if token["tipo"] in mapa_literais:
        return mapa_literais[token["tipo"]]

    if token["tipo"] == "TK_ID":
        simbolo = buscar_simbolo(token["valor"], escopos)
        if simbolo is None:
            erros.append(f"Erro semântico na linha {token['linha']}: variável '{token['valor']}' não foi declarada")
            return "erro"
        return simbolo["tipo"]

    return "erro"


def tipo_expressao(tokens_expr, escopos, erros):
    uteis = [t for t in tokens_expr if t["tipo"] not in ("TK_ABRE_PARENTESES", "TK_FECHA_PARENTESES")]
    if not uteis:
        return "erro"
    if len(uteis) == 1:
        return tipo_operando(uteis[0], escopos, erros)

    tipo_atual = tipo_operando(uteis[0], escopos, erros)
    for i in range(1, len(uteis), 2):
        op = uteis[i]
        if i + 1 >= len(uteis):
            erros.append(f"Erro semântico na linha {op['linha']}: expressão incompleta")
            return "erro"

        tipo_dir = tipo_operando(uteis[i + 1], escopos, erros)
        if op["tipo"] not in OPERADORES_ARITMETICOS:
            erros.append(f"Erro semântico na linha {op['linha']}: operador inválido em expressão")
            return "erro"

        if not eh_numerico(tipo_atual) or not eh_numerico(tipo_dir):
            erros.append(f"Erro semântico na linha {op['linha']}: operador '{op['valor']}' exige operandos numéricos")
            return "erro"

        if op["tipo"] == "TK_MODULO" and (tipo_atual != "int" or tipo_dir != "int"):
            erros.append(f"Erro semântico na linha {op['linha']}: operador '%' deve ser usado apenas com inteiros")
            return "erro"

        tipo_atual = "double" if "double" in (tipo_atual, tipo_dir) else ("float" if "float" in (tipo_atual, tipo_dir) else "int")

    return tipo_atual


def analisar_condicao(tokens_condicao, escopos, erros):
    sub_condicoes, atual = [], []

    for t in limpar_parenteses(tokens_condicao):
        if t["tipo"] in OPERADORES_LOGICOS:
            sub_condicoes.append(atual)
            atual = []
        else:
            atual.append(t)
    if atual:
        sub_condicoes.append(atual)

    for cond in sub_condicoes:
        while cond and cond[0]["tipo"] == "TK_NOT":
            cond = cond[1:]

        idx_comp = next((idx for idx, t in enumerate(cond) if t["tipo"] in OPERADORES_RELACIONAIS), None)
        if idx_comp is None or idx_comp == 0 or idx_comp == len(cond) - 1:
            erros.append(f"Erro semântico na linha {cond[0]['linha'] if cond else 0}: condição inválida")
            continue

        op = cond[idx_comp]
        tipo_esq = tipo_expressao(cond[:idx_comp], escopos, erros)
        tipo_dir = tipo_expressao(cond[idx_comp + 1:], escopos, erros)

        if op["tipo"] in ("TK_MAIOR", "TK_MAIOR_IGUAL", "TK_MENOR", "TK_MENOR_IGUAL"):
            if not eh_numerico(tipo_esq) or not eh_numerico(tipo_dir):
                erros.append(f"Erro semântico na linha {op['linha']}: comparação '{op['valor']}' exige valores numéricos")
        elif tipo_esq != "erro" and tipo_dir != "erro":
            if tipo_esq != tipo_dir and not (eh_numerico(tipo_esq) and eh_numerico(tipo_dir)):
                erros.append(f"Erro semântico na linha {op['linha']}: comparação entre tipos incompatíveis")


def analisar_semantico(tokens):
    escopos, historico, erros = [{}], {}, []

    for linha_tokens in separar_por_linha(tokens):
        primeiro = linha_tokens[0]
        tipo_p = primeiro["tipo"]

        if tipo_p in TIPOS_DECLARACAO:
            tipo_var = TIPOS_DECLARACAO[tipo_p]
            nome = linha_tokens[1]["valor"] if len(linha_tokens) > 1 else ""
            linha = primeiro["linha"]

            if nome in escopos[-1]:
                erros.append(f"Erro semântico na linha {linha}: variável '{nome}' já foi declarada neste escopo")
                continue

            tipo_val = tipo_expressao(linha_tokens[3:], escopos, erros)
            if tipo_val != "erro" and tipo_val not in REGRAS_ATRIBUICAO.get(tipo_var, ()):
                erros.append(f"Erro semântico na linha {linha}: não é possível atribuir valor do tipo {tipo_val} para variável do tipo {tipo_var}")

            escopos[-1][nome] = historico[nome] = {"tipo": tipo_var, "linha": linha}

        elif tipo_p == "TK_ID":
            nome, linha = primeiro["valor"], primeiro["linha"]
            simbolo = buscar_simbolo(nome, escopos)
            if simbolo is None:
                erros.append(f"Erro semântico na linha {linha}: variável '{nome}' não foi declarada")
                continue

            tipo_var = simbolo["tipo"]
            op_atr = linha_tokens[1]["tipo"] if len(linha_tokens) > 1 else ""
            tipo_val = tipo_expressao(linha_tokens[2:], escopos, erros)

            if op_atr in ("TK_ATRIBUICAO_SOMA", "TK_ATRIBUICAO_SUBTRACAO"):
                if not eh_numerico(tipo_var) or not eh_numerico(tipo_val):
                    erros.append(f"Erro semântico na linha {linha}: atribuição composta exige variável e valor numéricos")
            elif tipo_val != "erro" and tipo_val not in REGRAS_ATRIBUICAO.get(tipo_var, ()):
                erros.append(f"Erro semântico na linha {linha}: não é possível atribuir valor do tipo {tipo_val} para variável do tipo {tipo_var}")

        elif tipo_p in ("TK_IF", "TK_WHILE"):
            pos = next((i for i, t in enumerate(linha_tokens) if t["tipo"] == "TK_ABRE_CHAVES"), len(linha_tokens))
            analisar_condicao(linha_tokens[1:pos], escopos, erros)
            escopos.append({})

        elif tipo_p in ("TK_FECHA_CHAVES", "TK_ELSE"):
            if tipo_p == "TK_FECHA_CHAVES" and len(escopos) > 1:
                escopos.pop()
            if tipo_p == "TK_ELSE" or any(t["tipo"] == "TK_ELSE" for t in linha_tokens):
                escopos.append({})

        elif tipo_p == "TK_PRINT":
            internos = limpar_parenteses(linha_tokens[1:])
            if internos and internos[0]["tipo"] in ("TK_VALOR_STRING", "TK_VALOR_CHAR"):
                tipo_operando(internos[0], escopos, erros)
            else:
                tipo_expressao(internos, escopos, erros)

        elif tipo_p == "TK_RETURN":
            tipo_expressao(linha_tokens[1:], escopos, erros)

    return (False, erros, historico) if erros else (True, ["Código aceito pelo analisador semântico."], historico)


def formatar_tabela_simbolos(tabela_simbolos):
    linhas = [f"{nome} | tipo: {d['tipo']} | declarada na linha: {d['linha']}" for nome, d in tabela_simbolos.items()]
    return "Tabela de símbolos:\n" + "\n".join(linhas) + "\n"


def salvar_semantico(mensagens, tabela_simbolos, nome_arquivo="semantico_saida.txt"):
    with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(mensagens) + "\n\n" + formatar_tabela_simbolos(tabela_simbolos))
