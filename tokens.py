TIPOS_VARIAVEIS = {
    "int": "TK_INT",
    "double": "TK_DOUBLE",
    "float": "TK_FLOAT",
    "char": "TK_CHAR",
    "string": "TK_STRING",
}

PALAVRAS_RESERVADAS = {
    "if": "TK_IF",
    "else": "TK_ELSE",
    "while": "TK_WHILE",
    "print": "TK_PRINT",
    "//": "TK_COMENTARIO",
    "return": "TK_RETURN",
    "and": "TK_AND",
    "or": "TK_OR",
    "not": "TK_NOT",
}

OPERADORES_MATEMATICOS = {
    "+": "TK_SOMA",
    "-": "TK_SUBTRACAO",
    "*": "TK_MULTIPLICACAO",
    "/": "TK_DIVISAO",
    "^": "TK_EXPONENCIAL",
    "%": "TK_MODULO",
}

OPERADORES_COMPARACAO = {
    "==": "TK_IGUALDADE",
    "!=": "TK_DIFERENTE",
    ">=": "TK_MAIOR_IGUAL",
    "<=": "TK_MENOR_IGUAL",
    ">": "TK_MAIOR",
    "<": "TK_MENOR",
}

SIMBOLOS = {
    "+=": "TK_ATRIBUICAO_SOMA",
    "-=": "TK_ATRIBUICAO_SUBTRACAO",
    "=": "TK_ATRIBUICAO",
    "$": "TK_CIFRA",
    "(": "TK_ABRE_PARENTESES",
    ")": "TK_FECHA_PARENTESES",
    "{": "TK_ABRE_CHAVES",
    "}": "TK_FECHA_CHAVES",
    ":": "TK_DOIS_PONTOS",
    ";": "TK_PONTO_E_VIRGULA",
}

TIPOS_DECLARACAO = {
    "TK_INT": "int",
    "TK_FLOAT": "float",
    "TK_DOUBLE": "double",
    "TK_STRING": "string",
    "TK_CHAR": "char",
}

OPERADORES_ARITMETICOS_SET = set(OPERADORES_MATEMATICOS.values())
OPERADORES_RELACIONAIS_SET = set(OPERADORES_COMPARACAO.values())
OPERADORES_LOGICOS_SET = {"TK_AND", "TK_OR"}
