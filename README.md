# Triply Compiler & Emulator

Compilador e emulador completo para a linguagem de programação **Triply** (`.trp`), desenvolvido em **Python**. O projeto implementa todas as etapas clássicas de um compilador — da análise léxica até a otimização e execução do código — sem dependências externas.

---

## ⚙️ Pipeline de Compilação (5 Fases)

O fluxo de execução do `CompiladorTriply` segue cinco estágios sequenciais:

1. **Análise Léxica (`lexer.py`)**
   - Converte o código-fonte em uma lista de tokens com rastreamento de linha.
   - Suporta tipos primitivos, operadores aritméticos, relacionais e lógicos, comentários de linha (`//`), strings, chars e reconhecimento direto de números negativos.
   - Gera `output/tokens_saida.txt`.

2. **Análise Sintática (`parser.py` + `tabela_parsing.py`)**
   - Parser preditivo **LL(1)** guiado por tabela.
   - Valida a estrutura gramatical do programa e constrói uma árvore sintática simplificada (removendo nós auxiliares e `ε`).
   - Gera `output/arvore_sintatica.txt`.

3. **Análise Semântica (`semantic.py`)**
   - Gerencia tabela de símbolos e escopos aninhados (`if`, `else`, `while`).
   - Verifica declaração prévia, redeclaração no mesmo escopo, compatibilidade de tipos em atribuições/operações e validade de condições.
   - Gera `output/semantico_saida.txt`.

4. **Otimização de Código (`optimizer.py`)**
   - Aplica **propagação de constantes** e ***constant folding*** em expressões matemáticas.
   - Realiza **eliminação de código morto** após comandos `return`.
   - Gera `output/codigo_otimizado.txt`.

5. **Emulação e Execução (`code_generator.py`)**
   - Avalia expressões respeitando precedência de operadores e parênteses.
   - Executa estruturas de controle (`if/else`, `while` com proteção contra loop infinito), atribuições compostas (`+=`, `-=`), `print` e `return`.
   - Gera `output/emulacao_saida.txt`.

---

## ✨ Recursos da Linguagem Triply

- **Tipos de dados:** `int`, `float`, `double`, `char`, `string`
- **Operadores aritméticos:** `+`, `-`, `*`, `/`, `%`, `^`
- **Atribuição:** `=`, `+=`, `-=`
- **Operadores relacionais:** `==`, `!=`, `>`, `>=`, `<`, `<=`
- **Operadores lógicos:** `and`, `or`, `not`
- **Controle de fluxo:** `if`, `else`, `while`
- **Entrada/Saída e retorno:** `print(...)`, `return`
- **Comentários:** `// comentário de linha`

---

## 📁 Estrutura do Projeto

```text
triply-compiler/
├── main.py              # Orquestrador do pipeline (CompiladorTriply)
├── tokens.py            # Dicionários de tokens e constantes compartilhadas
├── lexer.py             # Analisador léxico
├── tabela_parsing.py    # Tabela preditiva LL(1) e conjuntos FOLLOW
├── parser.py            # Analisador sintático e geração da árvore
├── semantic.py          # Analisador semântico e tabela de símbolos
├── optimizer.py         # Otimizador de código
├── code_generator.py    # Emulador / executor do código
├── exemplo.trp          # Código de exemplo na linguagem Triply
└── output/              # Arquivos gerados automaticamente (ignorado no Git)
```

---

## 🚀 Como Executar

### Pré-requisitos
- Python 3.10+ (nenhuma biblioteca externa necessária)

### Executando o arquivo padrão (`exemplo.trp`)
```bash
python main.py
```

### Executando outro arquivo `.trp`
```bash
python main.py seu_arquivo.trp
```

Ao final da execução, todos os relatórios intermediários e o resultado da emulação serão salvos automaticamente na pasta `output/`.

---

## 💻 Exemplo de Código (`.trp`)

```text
// Exemplo completo em Triply: constantes, controle de fluxo e otimização
int base = 10
int ajuste = -4
int limite = base + ajuste * 2   // Otimizado para: 2 (constant folding)

float taxa = 2.5
string titulo = "=== Contagem Triply ==="
print(titulo)

int contador = 0
int acumulador = 0

while (contador < limite and not acumulador == 99) {
    acumulador += (contador + 1) * 3
    contador += 1
}

if (acumulador >= 10 or limite > 0) {
    print("Acumulador final:")
    print(acumulador)
} else {
    print("Nenhum valor acumulado")
}

return acumulador

// Código morto (removido automaticamente pelo otimizador)
int morto = 123
print(morto)
```

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.
