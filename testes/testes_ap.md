# Testes — Autômato de Pilha (Palíndromos sobre {a, b})

Aceitação por estado final (`q8`). Simulação por BFS sobre configurações
`(estado, posição, pilha)`, explorando o não determinismo da adivinhação do meio.

## Tabela de Casos de Teste

| #  | Entrada      | Esperado | Obtido    | Justificativa                          |
|----|--------------|----------|-----------|----------------------------------------|
| T1 | `aba`        | ACEITA   | ACEITA ✓  | Palíndromo ímpar (meio `b`)            |
| T2 | `abba`       | ACEITA   | ACEITA ✓  | Palíndromo par                         |
| T3 | `aabaa`      | ACEITA   | ACEITA ✓  | Palíndromo ímpar com repetição         |
| T4 | `ab`         | REJEITA  | REJEITA ✗ | Não é palíndromo (`ab ≠ ba`)           |
| T5 | `abb`        | REJEITA  | REJEITA ✗ | Não é palíndromo (`abb ≠ bba`)         |
| T6 | `ε` (vazia)  | ACEITA   | ACEITA ✓  | ε é palíndromo por definição (fronteira) |

Os seis casos cobrem aceitos, rejeitados e o caso de fronteira (cadeia vazia),
atendendo ao mínimo de três entradas exigido pela lauda. Todos são verificados
por `assert` no bloco `__main__` de `implementacoes/ap_palindromo.py`.

---

## Rastreamento por Caso

### T1 — `aba` (ACEITA)

```
Passo 1: q0  lê='a'  topo='Z0'  → não altera     → q1  | pilha: [Z0]
Passo 2: q1  lê='a'  topo='Z0'  → empilha 'a'    → q1  | pilha: [Z0, a]
Passo 3: q1  lê='b'  topo='a'   → não altera     → q2  | pilha: [Z0, a]
Passo 4: q2  lê='b'  topo='a'   → não altera     → q5  | pilha: [Z0, a]   (ramo ímpar 'b')
Passo 5: q5  lê='a'  topo='a'   → não altera     → q6  | pilha: [Z0, a]
Passo 6: q6  lê='a'  topo='a'   → desempilha 'a' → q6  | pilha: [Z0]
Passo 7: q6  lê='ε'  topo='Z0'  → não altera     → q7  | pilha: [Z0]
Passo 8: q7  lê='ε'  topo='Z0'  → não altera     → q8  | pilha: [Z0]   → ACEITA ✓
```

O ramo aceitante empilha a primeira metade (`a`), adivinha o meio ímpar `b`
(estado `q5`, que consome o símbolo central sem empilhar) e desempilha casando
a segunda metade (`a`).

### T2 — `abba` (ACEITA)

```
Passo 1: q0  lê='a'  topo='Z0'  → não altera     → q1  | pilha: [Z0]
Passo 2: q1  lê='a'  topo='Z0'  → empilha 'a'    → q1  | pilha: [Z0, a]
Passo 3: q1  lê='b'  topo='a'   → empilha 'b'    → q1  | pilha: [Z0, a, b]
Passo 4: q1  lê='b'  topo='b'   → não altera     → q2  | pilha: [Z0, a, b]
Passo 5: q2  lê='b'  topo='b'   → não altera     → q3  | pilha: [Z0, a, b]   (ramo PAR)
Passo 6: q3  lê='b'  topo='b'   → não altera     → q6  | pilha: [Z0, a, b]
Passo 7: q6  lê='b'  topo='b'   → desempilha 'b' → q6  | pilha: [Z0, a]
Passo 8: q6  lê='a'  topo='a'   → desempilha 'a' → q6  | pilha: [Z0]
Passo 9: q6  lê='ε'  topo='Z0'  → não altera     → q7  | pilha: [Z0]
Passo 10: q7 lê='ε'  topo='Z0'  → não altera     → q8  | pilha: [Z0]   → ACEITA ✓
```

Comprimento par: empilha `a, b`, adivinha o meio sem símbolo central (`q3`) e
desempilha casando `b, a`.

### T3 — `aabaa` (ACEITA)

```
Passo 1: q0  lê='a'  topo='Z0'  → não altera     → q1  | pilha: [Z0]
Passo 2: q1  lê='a'  topo='Z0'  → empilha 'a'    → q1  | pilha: [Z0, a]
Passo 3: q1  lê='a'  topo='a'   → empilha 'a'    → q1  | pilha: [Z0, a, a]
Passo 4: q1  lê='b'  topo='a'   → não altera     → q2  | pilha: [Z0, a, a]
Passo 5: q2  lê='b'  topo='a'   → não altera     → q5  | pilha: [Z0, a, a]   (ramo ímpar 'b')
Passo 6: q5  lê='a'  topo='a'   → não altera     → q6  | pilha: [Z0, a, a]
Passo 7: q6  lê='a'  topo='a'   → desempilha 'a' → q6  | pilha: [Z0, a]
Passo 8: q6  lê='a'  topo='a'   → desempilha 'a' → q6  | pilha: [Z0]
Passo 9: q6  lê='ε'  topo='Z0'  → não altera     → q7  | pilha: [Z0]
Passo 10: q7 lê='ε'  topo='Z0'  → não altera     → q8  | pilha: [Z0]   → ACEITA ✓
```

### T4 — `ab` (REJEITA)

Nenhum ramo da árvore de não determinismo leva a `q8` com a entrada totalmente
consumida e a pilha esvaziada:

- Ramo par: empilha `a`, casa contra `b` em `q6` → topo `a` ≠ `b` → vai ao poço `q9`.
- Ramos ímpares: ao consumir o símbolo central, sobra símbolo sem casamento → poço `q9`.

```
RESULTADO: REJEITA ✗
```

### T5 — `abb` (REJEITA)

Análogo a T4: toda tentativa de partição deixa um símbolo sem casar (`abb` lido
ao contrário é `bba`), conduzindo todos os ramos ao estado poço `q9`.

```
RESULTADO: REJEITA ✗
```

### T6 — `ε` (ACEITA)

```
Passo 1: q0  lê='ε'  topo='Z0'  → não altera → q1  | pilha: [Z0]
Passo 2: q1  lê='ε'  topo='Z0'  → não altera → q2  | pilha: [Z0]
Passo 3: q2  lê='ε'  topo='Z0'  → não altera → q3  | pilha: [Z0]   (ramo PAR)
Passo 4: q3  lê='ε'  topo='Z0'  → não altera → q6  | pilha: [Z0]
Passo 5: q6  lê='ε'  topo='Z0'  → não altera → q7  | pilha: [Z0]
Passo 6: q7  lê='ε'  topo='Z0'  → não altera → q8  | pilha: [Z0]   → ACEITA ✓
```

A cadeia vazia percorre apenas ε-transições até a aceitação, sem nunca empilhar.

---

## Como reproduzir

```bash
python implementacoes/ap_palindromo.py
```

O script imprime o rastreamento de cada caso e valida os 6 resultados via `assert`
(falha em qualquer divergência). Saída em UTF-8 garantida também no Windows.
