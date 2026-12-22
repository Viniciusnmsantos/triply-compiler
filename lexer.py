from tokens import (
    TIPOS_VARIAVEIS,
    PALAVRAS_RESERVADAS,
    OPERADORES_MATEMATICOS,
    OPERADORES_COMPARACAO,
    SIMBOLOS
)


class AnalisadorLexico:
    def __init__(self, codigo_fonte):
        self.codigo = codigo_fonte
        self.posicao = 0
        self.linha = 1
        self.tokens = []
        self.tamanho = len(codigo_fonte)

        self.reservadas = {}
        self.reservadas.update(TIPOS_VARIAVEIS)
        self.reservadas.update(PALAVRAS_RESERVADAS)

    def _adicionar_token(self, tipo, valor, linha=None):
        linha_token = linha if linha is not None else self.linha
        self.tokens.append({
            "tipo": tipo,
            "valor": valor,
            "linha": linha_token
        })

    def _eh_inicio_id(self, caractere):
        return caractere.isalpha() or caractere == "_"

    def _eh_parte_id(self, caractere):
        return caractere.isalnum() or caractere == "_"

    def _eh_numero_negativo(self):
        if self.codigo[self.posicao] != "-":
            return False
        if self.posicao + 1 >= self.tamanho or not self.codigo[self.posicao + 1].isdigit():
            return False
        if not self.tokens:
            return True
        ultimo_tipo = self.tokens[-1]["tipo"]
        return ultimo_tipo not in ("TK_NUM_INT", "TK_NUM_FLOAT", "TK_ID", "TK_FECHA_PARENTESES")

    def analisar(self):
        while self.posicao < self.tamanho:
            caractere = self.codigo[self.posicao]

            if caractere in " \t\r":
                self.posicao += 1
                continue

            if caractere == "\n":
                self.linha += 1
                self.posicao += 1
                continue

            if self.codigo[self.posicao:self.posicao + 2] == "//":
                inicio = self.posicao
                self.posicao += 2

                while self.posicao < self.tamanho and self.codigo[self.posicao] != "\n":
                    self.posicao += 1

                self._adicionar_token("TK_COMENTARIO", self.codigo[inicio:self.posicao])
                continue

            if caractere == '"':
                inicio = self.posicao
                self.posicao += 1

                while self.posicao < self.tamanho and self.codigo[self.posicao] != '"' and self.codigo[self.posicao] != "\n":
                    self.posicao += 1

                if self.posicao >= self.tamanho or self.codigo[self.posicao] == "\n":
                    self._adicionar_token("ERRO_LEXICO", self.codigo[inicio:self.posicao])
                else:
                    self.posicao += 1
                    self._adicionar_token("TK_VALOR_STRING", self.codigo[inicio:self.posicao])
                continue

            if caractere == "'":
                inicio = self.posicao
                self.posicao += 1

                while self.posicao < self.tamanho and self.codigo[self.posicao] != "'" and self.codigo[self.posicao] != "\n":
                    self.posicao += 1

                if self.posicao >= self.tamanho or self.codigo[self.posicao] == "\n":
                    self._adicionar_token("ERRO_LEXICO", self.codigo[inicio:self.posicao])
                else:
                    self.posicao += 1
                    valor_char = self.codigo[inicio:self.posicao]

                    if len(valor_char) == 3:
                        self._adicionar_token("TK_VALOR_CHAR", valor_char)
                    else:
                        self._adicionar_token("ERRO_LEXICO", valor_char)
                continue

            if caractere.isdigit() or self._eh_numero_negativo():
                inicio = self.posicao
                if caractere == "-":
                    self.posicao += 1

                while self.posicao < self.tamanho and self.codigo[self.posicao].isdigit():
                    self.posicao += 1

                if self.posicao < self.tamanho and self.codigo[self.posicao] == ".":
                    self.posicao += 1
                    if self.posicao < self.tamanho and self.codigo[self.posicao].isdigit():
                        while self.posicao < self.tamanho and self.codigo[self.posicao].isdigit():
                            self.posicao += 1
                        self._adicionar_token("TK_NUM_FLOAT", self.codigo[inicio:self.posicao])
                    else:
                        self._adicionar_token("ERRO_LEXICO", self.codigo[inicio:self.posicao])
                else:
                    self._adicionar_token("TK_NUM_INT", self.codigo[inicio:self.posicao])
                continue

            if self._eh_inicio_id(caractere):
                inicio = self.posicao

                while self.posicao < self.tamanho and self._eh_parte_id(self.codigo[self.posicao]):
                    self.posicao += 1
                palavra = self.codigo[inicio:self.posicao]

                if palavra in self.reservadas:
                    self._adicionar_token(self.reservadas[palavra], palavra)
                else:
                    self._adicionar_token("TK_ID", palavra)
                continue

            dois = self.codigo[self.posicao:self.posicao + 2]
            if dois in OPERADORES_COMPARACAO:
                self._adicionar_token(OPERADORES_COMPARACAO[dois], dois)
                self.posicao += 2
                continue
            if dois in SIMBOLOS:
                self._adicionar_token(SIMBOLOS[dois], dois)
                self.posicao += 2
                continue

            if caractere in OPERADORES_COMPARACAO:
                self._adicionar_token(OPERADORES_COMPARACAO[caractere], caractere)
                self.posicao += 1
                continue
            if caractere in OPERADORES_MATEMATICOS:
                self._adicionar_token(OPERADORES_MATEMATICOS[caractere], caractere)
                self.posicao += 1
                continue
            if caractere in SIMBOLOS:
                self._adicionar_token(SIMBOLOS[caractere], caractere)
                self.posicao += 1
                continue

            self._adicionar_token("ERRO_LEXICO", caractere)
            self.posicao += 1

        return self.tokens


def analisar_codigo(codigo):
    analisador = AnalisadorLexico(codigo)
    return analisador.analisar()


def mostrar_tokens(tokens):
    for token in tokens:
        print(f"Linha {token['linha']} | {token['tipo']} | {token['valor']}")


def salvar_tokens(tokens, nome_arquivo="tokens_saida.txt"):
    with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
        for token in tokens:
            arquivo.write(f"Linha {token['linha']} | {token['tipo']} | {token['valor']}\n")
