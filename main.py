import os
import sys

from lexer import analisar_codigo, mostrar_tokens, salvar_tokens
from parser import analisar_sintatico, salvar_arvore
from semantic import analisar_semantico, formatar_tabela_simbolos, salvar_semantico
from optimizer import otimizar_codigo, salvar_codigo_otimizado
from code_generator import emular_codigo, salvar_emulacao


class CompiladorTriply:
    """Orquestra as 5 fases do compilador e emulador da linguagem Triply."""

    def __init__(self, diretorio_base: str, nome_arquivo: str = "exemplo.trp"):
        self.diretorio = diretorio_base
        self.caminho_entrada = os.path.join(self.diretorio, nome_arquivo)
        self.pasta_saida = os.path.join(self.diretorio, "output")
        self.codigo_fonte = ""
        self.tokens = []

    def _caminho_saida(self, nome_arquivo: str) -> str:
        os.makedirs(self.pasta_saida, exist_ok=True)
        return os.path.join(self.pasta_saida, nome_arquivo)

    def carregar_codigo(self) -> bool:
        try:
            with open(self.caminho_entrada, "r", encoding="utf-8") as arquivo:
                self.codigo_fonte = arquivo.read()
            return True
        except FileNotFoundError:
            print(f"Erro: arquivo '{self.caminho_entrada}' não encontrado.")
            return False

    def executar_lexico(self) -> None:
        print("----- 1. ANÁLISE LÉXICA -----")
        self.tokens = analisar_codigo(self.codigo_fonte)
        mostrar_tokens(self.tokens)
        salvar_tokens(self.tokens, self._caminho_saida("tokens_saida.txt"))

    def executar_sintatico(self) -> bool:
        print("\n----- 2. ANÁLISE SINTÁTICA -----")
        sucesso, mensagem, arvore = analisar_sintatico(self.tokens)
        print(mensagem)

        if sucesso:
            caminho = self._caminho_saida("arvore_sintatica.txt")
            salvar_arvore(arvore, caminho)
            print(f"Árvore sintática salva em {caminho}")
        return sucesso

    def executar_semantico(self) -> bool:
        print("\n----- 3. ANÁLISE SEMÂNTICA -----")
        sucesso, mensagens, tabela_simbolos = analisar_semantico(self.tokens)
        for msg in mensagens:
            print(msg)

        if sucesso:
            print("\n" + formatar_tabela_simbolos(tabela_simbolos).strip())
            caminho = self._caminho_saida("semantico_saida.txt")
            salvar_semantico(mensagens, tabela_simbolos, caminho)
            print(f"Relatório semântico salvo em {caminho}")
        return sucesso

    def executar_otimizador(self) -> None:
        print("\n----- 4. OTIMIZAÇÃO DE CÓDIGO -----")
        codigo_otimizado, explicacoes = otimizar_codigo(self.tokens)

        print("Código otimizado:")
        for linha in codigo_otimizado:
            print(f"  {linha}")

        print("\nOtimizações aplicadas:")
        for exp in explicacoes:
            print(f"  - {exp}")

        caminho = self._caminho_saida("codigo_otimizado.txt")
        salvar_codigo_otimizado(codigo_otimizado, explicacoes, caminho)
        print(f"Código otimizado salvo em {caminho}")

    def executar_emulador(self) -> None:
        print("\n----- 5. EMULAÇÃO E EXECUÇÃO -----")
        memoria, saida, retorno = emular_codigo(self.tokens)

        print("Saída do programa:")
        if saida:
            for linha in saida:
                print(f"  {linha}")
        else:
            print("  (Nenhuma saída gerada)")

        print("\nMemória final:")
        for nome, valor in memoria.items():
            print(f"  {nome} = {valor}")

        print(f"\nRetorno: {retorno}")

        caminho = self._caminho_saida("emulacao_saida.txt")
        salvar_emulacao(memoria, saida, retorno, caminho)
        print(f"Resultado da emulação salvo em {caminho}")

    def compilar(self) -> None:
        if not self.carregar_codigo():
            return

        self.executar_lexico()

        if not self.executar_sintatico():
            print("\nProcesso abortado: Erro léxico ou sintático.")
            return

        if not self.executar_semantico():
            print("\nProcesso abortado: Erro semântico.")
            return

        self.executar_otimizador()
        self.executar_emulador()
        print("\nCompilação e emulação concluídas com sucesso!")


if __name__ == "__main__":
    diretorio_atual = os.path.dirname(os.path.abspath(__file__))
    arquivo_alvo = sys.argv[1] if len(sys.argv) > 1 else "exemplo.trp"

    compilador = CompiladorTriply(diretorio_atual, arquivo_alvo)
    compilador.compilar()
