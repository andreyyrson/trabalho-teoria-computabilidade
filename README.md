# Simuladores de Computabilidade — AV2

**Disciplina:** Teoria da Computabilidade  
**Curso:** Ciência da Computação — CC5NA  
**Instituição:** CESUPA  

---

## Problemática

Este projeto implementa dois modelos computacionais exigidos pela AV2 da disciplina Teoria da Computabilidade:

1. **Autômato de Pilha (AP)** — reconhecedor de palíndromos sobre o alfabeto `{a, b}`.
2. **Máquina de Turing Não Determinística (MTND)** — reconhecedor de strings que contêm a subcadeia `'aba'`.

Ambos os problemas exigem simulação formal com estados, transições e estruturas de dados explícitas (pilha para o AP, fita para a MTND), sem uso de funções prontas do Python que resolvam o problema diretamente (como `str.find()`, `'aba' in w` ou `w == w[::-1]`).

---

## Por que esses modelos foram escolhidos

### AP para palíndromos (Opção 9)

Um palíndromo é uma string que coincide com sua leitura inversa (`w = w^R`). Exemplos: `'aba'`, `'abba'`, `'aabaa'`. A cadeia vazia `ε` também é palíndromo.

Um **Autômato de Pilha** é o modelo mínimo capaz de reconhecer palíndromos porque:

- **Autômatos Finitos (AF)** não conseguem: eles não têm memória para "lembrar" a primeira metade da string.
- O AP usa a **pilha** como memória auxiliar: empilha os símbolos da primeira metade e, após adivinhar o ponto médio (via **não determinismo**), desempilha comparando com a segunda metade.
- O **não determinismo** é essencial porque o AP não pode contar o tamanho da entrada para saber onde está o meio.

### MTND para subcadeia `'aba'` (Opção 4)

O problema consiste em verificar se uma string sobre `{a, b}` contém a subcadeia `'aba'`.

Uma **Máquina de Turing Não Determinística** é adequada porque:

- O **não determinismo** é natural: em qualquer posição da fita, a máquina pode tentar iniciar o casamento com `'aba'` enquanto simultaneamente continua a varredura. Se um ramo encontrar o padrão, a máquina aceita.
- Uma MT determinística precisaria de backtracking explícito, tornando a máquina mais complexa.
- O problema verifica uma **propriedade local** (existência de padrão), distinta do palíndromo que verifica uma **propriedade global** (simetria da string inteira).

---

## O que o código faz

### `implementacoes/ap_palindromo.py` — Autômato de Pilha

Implementa a classe `PDA` que simula um AP formal com aceitação por estado final.

| Componente | Descrição |
|---|---|
| `states` | Conjunto de 10 estados (`q0` … `q9`) |
| `sigma` | Alfabeto de entrada: `{a, b}` |
| `gamma` | Alfabeto da pilha: `{a, b, Z0}` |
| `delta` | Dicionário de transições: `(estado, símbolo, topo_pilha) → [(novo_estado, ação)]` |
| `q0` | Estado inicial |
| `z0` | Símbolo de fundo de pilha |
| `accept_states` | Estados de aceitação (`{q9}`) |

**Métodos principais:**

- **`__init__()`** — Define os conjuntos formais e o dicionário `delta` com transições explícitas organizadas em fases: empilhamento (`q0`), não determinismo de adivinhação do meio (`q0 → q1/q2/q3/q4`), consumo do meio ímpar (`q2/q3`), desempilhamento com casamento (`q1`), varredura pós-erro (`q5/q6 → q8`) e aceitação (`q9`).

- **`get_transitions(state, symbol, stack_top)`** — Consulta `delta` e retorna a lista de transições possíveis para a tripla `(estado, símbolo_lido, topo_pilha)`.

- **`run(entrada)`** — Executa a simulação via **BFS sobre configurações**. Cada configuração é `(estado, posição_na_entrada, pilha, passos)`. A função:
  1. Inicializa a fila com `(q0, 0, [Z0], [])`.
  2. Desenfileira, verifica aceitação (`estado ∈ F` e `posição == len(entrada)`), consulta transições com símbolo e ε-transições.
  3. Para cada transição, clona a pilha, aplica `push`/`pop`/`nop`, registra o passo e enfileira a nova configuração.
  4. Se encontrar aceitação, imprime o rastreamento passo a passo e retorna `True`; senão, retorna `False`.

- **`processa(trans_list, consome)`** — Função interna de `run()` que itera sobre transições, clona a pilha, aplica a operação e enfileira. O parâmetro `consome` indica se a posição na entrada avança (`True` para transições com símbolo, `False` para ε).

- **Bloco `if __name__ == '__main__':`** — Executa 6 casos de teste obrigatórios com `assert`: `('aba', True)`, `('abba', True)`, `('aabaa', True)`, `('ab', False)`, `('abb', False)`, `('', True)`.

### `implementacoes/mtnd_subcadeia.py` — MT Não Determinística

Implementa a classe `NDTM` que simula uma MTND com aceitação por estado `qacc`.

| Componente | Descrição |
|---|---|
| `states` | Conjunto de 10 estados (`q0` … `q9`) |
| `sigma` | Alfabeto de entrada: `{a, b}` |
| `gamma` | Alfabeto da fita: `{a, b, B}` |
| `blank` | Símbolo branco `B` |
| `delta` | Dicionário de transições: `(estado, símbolo) → {(novo_estado, símbolo_escrito, direção)}` |
| `q0` | Estado inicial |
| `qacc` | Estado de aceitação (`q7`) |
| `qrej` | Estado de rejeição (`q8`) |

**Métodos principais:**

- **`__init__()`** — Define os conjuntos formais e o dicionário `delta`. As transições seguem uma estratégia de varredura com não determinismo: `q0` ramifica em continuar varrendo ou iniciar match ao ler `'a'`; `q1` espera `'b'` para formar `'ab'`; `q2` espera `'a'` para completar `'aba'`; `q3` confirma o padrão e varre até `B`; `q4` faz varredura pós-match; `q5`, `q6`, `q9` são estados auxiliares.

- **`get_transitions(state, symbol)`** — Consulta `delta` e retorna um **conjunto** (set) de transições para o par `(estado, símbolo)`. O retorno como `set` é essencial para representar o não determinismo.

- **`run(entrada)`** — Executa a simulação via **BFS sobre configurações da MTND**. Cada configuração é `(estado, fita_como_tupla, posição_cabeça, caminho, nível)`. A função:
  1. Constrói a fita inicial (`entrada + [B]`).
  2. Enfileira `(q0, tuple(fita), 0, [], 0)`.
  3. Desenfileira, verifica aceitação (`estado == qacc`) ou rejeição (`estado == qrej`).
  4. Para cada transição, clona a fita, escreve o símbolo, move a cabeça (R/L), expande a fita com `B` se necessário e enfileira.
  5. Se encontrar `qacc`, imprime o caminho aceitante e retorna `True`; senão, retorna `False`.

- **Bloco `if __name__ == '__main__':`** — Executa 6 casos de teste obrigatórios com `assert`: `('aba', True)`, `('abaab', True)`, `('baaba', True)`, `('bbb', False)`, `('aab', False)`, `('ab', False)`.

---

## Como executar

Requer **Python 3.10+** (sem bibliotecas externas).

```bash
# Autômato de Pilha — reconhece palíndromos
python implementacoes/ap_palindromo.py

# MT Não Determinística — reconhece subcadeia 'aba'
python implementacoes/mtnd_subcadeia.py
```

Cada script imprime o rastreamento passo a passo e verifica os 6 casos de teste via `assert`.

---

## Estrutura do repositório

```
.
├── README.md                              # Este arquivo
├── docs/
│   ├── pdr.md                               # Plano de Desenvolvimento
│   └── documentacao_av2.pdf                 # Documentação técnica completa
├── implementacoes/
│   ├── ap_palindromo.py                     # Simulador do AP
│   └── mtnd_subcadeia.py                    # Simulador da MTND
└── testes/
    ├── testes_ap.md                         # Casos de teste do AP com rastreamentos
    └── testes_mtnd.md                       # Casos de teste da MTND com árvores BFS
```

---

## Referências

1. DIVERIO, Tiarajú Asmuz; MENEZES, Paulo Blauth. **Teoria da Computação: Máquinas Universais e Computabilidade**. 3. ed. Porto Alegre: Bookman, 2011.
2. MENEZES, Paulo Blauth. **Linguagens Formais e Autômatos**. 6. ed. Porto Alegre: Bookman, 2011.
3. JFLAP — documentação oficial. Disponível em: https://www.jflap.org
