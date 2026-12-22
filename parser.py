from tabela_parsing import TABELA_PARSING

SIMBOLOS_ERRO = {
    "TK_ABRE_CHAVES": "{", "TK_FECHA_CHAVES": "}",
    "TK_ABRE_PARENTESES": "(", "TK_FECHA_PARENTESES": ")",
    "TK_ATRIBUICAO": "=", "TK_ATRIBUICAO_SOMA": "+=", "TK_ATRIBUICAO_SUBTRACAO": "-=",
    "TK_SOMA": "+", "TK_SUBTRACAO": "-", "TK_MULTIPLICACAO": "*",
    "TK_DIVISAO": "/", "TK_EXPONENCIAL": "^", "TK_MODULO": "%",
    "TK_MAIOR": ">", "TK_MENOR": "<", "TK_MAIOR_IGUAL": ">=", "TK_MENOR_IGUAL": "<=",
    "TK_IGUALDADE": "==", "TK_DIFERENTE": "!=",
    "TK_INT": "int", "TK_DOUBLE": "double", "TK_FLOAT": "float",
    "TK_CHAR": "char", "TK_STRING": "string",
    "TK_IF": "if", "TK_ELSE": "else", "TK_WHILE": "while",
    "TK_PRINT": "print", "TK_RETURN": "return", "TK_COMENTARIO": "//",
    "TK_AND": "and", "TK_OR": "or", "TK_NOT": "not",
    "$": "fim do arquivo"
}

NAO_TERMINAIS = {
    "S", "CMD", "DECL", "TIPO", "VAL", "ATR", "ATR2",
    "EXPR", "EXPR2", "TERMO", "TERMO2", "POT", "POT2", "FATOR",
    "OPERANDO", "IFELSE", "ELSE2", "WHILE", "BLOCO",
    "COND", "COND2", "COMP", "COMENT", "PRINT", "PRINT_VAL", "RETURN"
}

NOS_AUXILIARES = {
    "S", "CMD", "ATR2", "EXPR2", "TERMO2", "POT2", "ELSE2", "COND2"
}

NOS_INTERMEDIARIOS = {
    "TIPO", "VAL", "TERMO", "POT", "FATOR", "OPERANDO", "COMP", "PRINT_VAL"
}

TOKENS_PONTUACAO = {
    "TK_ABRE_CHAVES", "TK_FECHA_CHAVES",
    "TK_ABRE_PARENTESES", "TK_FECHA_PARENTESES"
}


class NoArvore:
    def __init__(self, nome, valor=""):
        self.nome = nome
        self.valor = valor
        self.filhos = []

    def simplificar(self, eh_raiz=True):
        novos_filhos = []

        for filho in self.filhos:
            if filho.nome == "ε" or filho.nome in TOKENS_PONTUACAO:
                continue

            filho_simplificado = filho.simplificar(eh_raiz=False)

            if filho_simplificado is None:
                continue

            if filho_simplificado.nome in NOS_AUXILIARES:
                novos_filhos.extend(filho_simplificado.filhos)

            elif filho_simplificado.nome in NOS_INTERMEDIARIOS and len(filho_simplificado.filhos) == 1:
                novos_filhos.append(filho_simplificado.filhos[0])
            else:
                novos_filhos.append(filho_simplificado)

        if not eh_raiz and self.nome in NAO_TERMINAIS and len(novos_filhos) == 0:
            return None

        nome_final = "PROGRAMA" if (eh_raiz and self.nome == "S") else self.nome
        no_limpo = NoArvore(nome_final, self.valor)
        no_limpo.filhos = novos_filhos
        return no_limpo

    def renderizar(self, nivel=0):
        espaco = "  " * nivel
        texto = f"{espaco}{self.nome} -> {self.valor}\n" if self.valor else f"{espaco}{self.nome}\n"
        for filho in self.filhos:
            texto += filho.renderizar(nivel + 1)
        return texto


class AnalisadorSintatico:
    def __init__(self, tokens):
        self.tokens_originais = tokens
        self.entrada = []
        self.raiz = NoArvore("S")
        self.pilha = [("$", None), ("S", self.raiz)]

    def _eh_terminal(self, simbolo):
        return simbolo not in NAO_TERMINAIS and simbolo != "ε"

    def _preparar_entrada(self):
        for token in self.tokens_originais:
            if token["tipo"] == "ERRO_LEXICO":
                return False, f"Erro léxico encontrado na linha {token['linha']}: {token['valor']}"
            self.entrada.append((token["tipo"], token["valor"], token["linha"]))

        ultima_linha = self.entrada[-1][2] if self.entrada else 1
        self.entrada.append(("$", "$", ultima_linha))
        return True, None

    def analisar(self):
        sucesso, erro = self._preparar_entrada()
        if not sucesso:
            return False, erro, None

        posicao = 0

        while self.pilha:
            topo, no_atual = self.pilha.pop()
            token_atual, valor_atual, linha_atual = self.entrada[posicao]

            if topo == "$" and token_atual == "$":
                return True, "Código aceito pelo analisador sintático.", self.raiz

            if self._eh_terminal(topo):
                if topo == token_atual:
                    if no_atual:
                        no_atual.valor = valor_atual
                    posicao += 1
                else:
                    esperado = SIMBOLOS_ERRO.get(topo, topo)
                    encontrado = SIMBOLOS_ERRO.get(token_atual, token_atual)
                    return False, f"Erro sintático na linha {linha_atual}: esperado '{esperado}', encontrado '{encontrado}'", self.raiz

            else:
                chave = (topo, token_atual)

                if chave not in TABELA_PARSING:
                    topo_legivel = SIMBOLOS_ERRO.get(topo, topo)
                    token_legivel = SIMBOLOS_ERRO.get(token_atual, token_atual)
                    return False, f"Erro sintático na linha {linha_atual}: não existe produção para M[{topo_legivel}, {token_legivel}]", self.raiz

                producao = TABELA_PARSING[chave]

                if producao == ["ε"]:
                    if no_atual:
                        no_atual.filhos.append(NoArvore("ε"))
                    continue

                filhos = []
                for simbolo in producao:
                    novo_no = NoArvore(simbolo)
                    filhos.append(novo_no)
                    if no_atual:
                        no_atual.filhos.append(novo_no)

                for simbolo, filho in reversed(list(zip(producao, filhos))):
                    self.pilha.append((simbolo, filho))

        return False, "Erro sintático: pilha finalizada antes do fim da entrada.", None


def analisar_sintatico(tokens):
    parser = AnalisadorSintatico(tokens)
    return parser.analisar()


def salvar_arvore(raiz, nome_arquivo):
    arvore_simplificada = raiz.simplificar(eh_raiz=True)
    with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write(arvore_simplificada.renderizar())