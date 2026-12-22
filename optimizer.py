from semantic import separar_por_linha
from code_generator import avaliar_expressao


def formatar_numero(valor):
    if isinstance(valor, float) and valor.is_integer():
        return str(int(valor))
    return str(valor)


def montar_linha(tokens_linha):
    valores = []
    for t in tokens_linha:
        if t["tipo"] in ("TK_ABRE_PARENTESES", "TK_FECHA_PARENTESES") and valores:
            valores[-1] = valores[-1] + t["valor"]
        else:
            valores.append(t["valor"])
    return " ".join(valores)


def otimizar_expressao(tokens_expr, constantes):
    tokens_sub = []
    teve_substituicao = False

    for t in tokens_expr:
        if t["tipo"] == "TK_ID" and t["valor"] in constantes:
            val_str = constantes[t["valor"]]
            tipo_num = "TK_NUM_FLOAT" if "." in val_str else "TK_NUM_INT"
            tokens_sub.append({"tipo": tipo_num, "valor": val_str, "linha": t.get("linha", 0)})
            teve_substituicao = True
        else:
            tokens_sub.append(t)

    if len(tokens_sub) == 1 and not teve_substituicao:
        return montar_linha(tokens_expr), False

    resultado = avaliar_expressao(tokens_sub, [{}])
    if resultado is not None and isinstance(resultado, (int, float)):
        return formatar_numero(resultado), True

    return montar_linha(tokens_expr), False


def otimizar_codigo(tokens):
    constantes, codigo_otimizado, explicacoes = {}, [], []
    encontrou_return, dentro_bloco = False, 0

    for linha_tokens in separar_por_linha(tokens):
        if encontrou_return and dentro_bloco == 0:
            explicacoes.append(f"Código morto removido após return na linha {linha_tokens[0]['linha']}.")
            continue

        tipos = [t["tipo"] for t in linha_tokens]
        if "TK_ABRE_CHAVES" in tipos:
            dentro_bloco += tipos.count("TK_ABRE_CHAVES")
            constantes.clear()
        if "TK_FECHA_CHAVES" in tipos:
            dentro_bloco = max(0, dentro_bloco - tipos.count("TK_FECHA_CHAVES"))
            constantes.clear()

        primeiro = linha_tokens[0]
        tipo_p = primeiro["tipo"]

        if tipo_p in ("TK_INT", "TK_FLOAT", "TK_DOUBLE"):
            nome, tokens_expr = linha_tokens[1]["valor"], linha_tokens[3:]
            expr_otim, mudou = otimizar_expressao(tokens_expr, constantes)

            if mudou and dentro_bloco == 0:
                constantes[nome] = expr_otim
                codigo_otimizado.append(f"{primeiro['valor']} {nome} = {expr_otim}")
                explicacoes.append(f"Linha {primeiro['linha']}: expressão constante otimizada para {expr_otim}.")
            else:
                if len(tokens_expr) == 1 and tokens_expr[0]["tipo"] in ("TK_NUM_INT", "TK_NUM_FLOAT") and dentro_bloco == 0:
                    constantes[nome] = tokens_expr[0]["valor"]
                else:
                    constantes.pop(nome, None)
                codigo_otimizado.append(montar_linha(linha_tokens))

        elif tipo_p == "TK_ID" and len(linha_tokens) >= 3:
            nome, op_atr, tokens_expr = primeiro["valor"], linha_tokens[1]["valor"], linha_tokens[2:]
            expr_otim, mudou = otimizar_expressao(tokens_expr, constantes)

            if op_atr == "=" and mudou and dentro_bloco == 0:
                constantes[nome] = expr_otim
                codigo_otimizado.append(f"{nome} = {expr_otim}")
                explicacoes.append(f"Linha {primeiro['linha']}: atribuição otimizada para {expr_otim}.")
            else:
                constantes.pop(nome, None)
                codigo_otimizado.append(montar_linha(linha_tokens))

        elif tipo_p == "TK_RETURN":
            if dentro_bloco == 0:
                encontrou_return = True
            codigo_otimizado.append(montar_linha(linha_tokens))

        else:
            codigo_otimizado.append(montar_linha(linha_tokens))

    if not explicacoes:
        explicacoes.append("Nenhuma expressão constante foi encontrada para otimização.")

    return codigo_otimizado, explicacoes


def salvar_codigo_otimizado(codigo_otimizado, explicacoes, nome_arquivo="codigo_otimizado.txt"):
    with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write("Código otimizado:\n" + "\n".join(codigo_otimizado) + "\n\nOtimizações aplicadas:\n" + "\n".join(explicacoes) + "\n")