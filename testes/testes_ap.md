# Testes — Autômato de Pilha (Palíndromos sobre {a, b})

## Tabela de Casos de Teste

| # | Entrada | Esperado | Resultado | Justificativa |
|---|---------|----------|-----------|---------------|
| T1 | `aba` | ACEITA | ACEITA ✓ | Palíndromo ímpar simples |
| T2 | `abba` | ACEITA | ACEITA ✓ | Palíndromo par simples |
| T3 | `aabaa` | ACEITA | ACEITA ✓ | Palíndromo ímpar com repetição |
| T4 | `ab` | REJEITA | REJEITA ✗ | Não é palíndromo |
| T5 | `abb` | REJEITA | REJEITA ✗ | Não é palíndromo |
| T6 | `ε` (vazio) | ACEITA | ACEITA ✓ | ε é palíndromo por definição |

---

## Rastreamento por Caso

### T1 — `aba` (ACEITA)

```
Entrada: "aba"

Passo 1: q0  lê='a'  topo='Z0'  → empilha 'a'  → q0  | pilha: [Z0, a]
Passo 2: q0  lê='b'  topo='a'   → não altera   → q3  | pilha: [Z0, a]
Passo 3: q3  lê='b'  topo='a'   → não altera   → q1  | pilha: [Z0, a]
Passo 4: q1  lè='a'  topo='a'   → desempilha   → q1  | pilha: [Z0]
Passo 5: q1  lê='ε'  topo='Z0'  → não altera   → q9

RESULTADO: ACEITA ✓
```

**Explicação:** O AP empilha `'a'`, adivinha (não determinismo) que o meio é `'b'` via q3, consome o meio e depois desempilha `'a'` casando com o último símbolo da entrada.

---

### T2 — `abba` (ACEITA)

```
Entrada: "abba"

Passo 1: q0  lê='a'  topo='Z0'  → empilha 'a'  → q0  | pilha: [Z0, a]
Passo 2: q0  lê='b'  topo='a'   → empilha 'b'  → q0  | pilha: [Z0, a, b]
Passo 3: q0  lê='b'  topo='b'   → não altera   → q1  | pilha: [Z0, a, b]
Passo 4: q1  lê='b'  topo='b'   → desempilha   → q1  | pilha: [Z0, a]
Passo 5: q1  lê='a'  topo='a'   → desempilha   → q1  | pilha: [Z0]
Passo 6: q1  lê='ε'  topo='Z0'  → não altera   → q9

RESULTADO: ACEITA ✓
```

**Explicação:** O AP empilha `'a'` e `'b'`, adivinha meio par via q1, desempilha `'b'` e `'a'` casando com a segunda metade da entrada.

---

### T3 — `aabaa` (ACEITA)

```
Entrada: "aabaa"

Passo 1: q0  lê='a'  topo='Z0'  → empilha 'a'  → q0  | pilha: [Z0, a]
Passo 2: q0  lê='a'  topo='a'   → empilha 'a'  → q0  | pilha: [Z0, a, a]
Passo 3: q0  lê='b'  topo='a'   → não altera   → q3  | pilha: [Z0, a, a]
Passo 4: q3  lê='b'  topo='a'   → não altera   → q1  | pilha: [Z0, a, a]
Passo 5: q1  lê='a'  topo='a'   → desempilha   → q1  | pilha: [Z0, a]
Passo 6: q1  lê='a'  topo='a'   → desempilha   → q1  | pilha: [Z0]
Passo 7: q1  lê='ε'  topo='Z0'  → não altera   → q9

RESULTADO: ACEITA ✓
```

**Explicação:** Empilha os dois primeiros `'a'`, adivinha meio `'b'`, desempilha os dois últimos `'a'` casando com a segunda metade.

---

### T4 — `ab` (REJEITA)

```
Entrada: "ab"

Nenhum caminho levou à aceitação.

RESULTADO: REJEITA ✗
```

**Explicação:** Nenhum ramo do não determinismo consegue casar pilha com entrada até o fim. Todos os caminhos morrem em estado de erro ou sem transições.

---

### T5 — `abb` (REJEITA)

```
Entrada: "abb"

Nenhum caminho levou à aceitação.

RESULTADO: REJEITA ✗
```

**Explicação:** Idem T4 — não há forma de casar a pilha com a segunda metade da string.

---

### T6 — `ε` (ACEITA)

```
Entrada: ""

Passo 1: q0  lê='ε'  topo='Z0'  → não altera   → q4  | pilha: [Z0]
Passo 2: q4  lê='ε'  topo='Z0'  → não altera   → q9

RESULTADO: ACEITA ✓
```

**Explicação:** A cadeia vazia é palíndromo por definição. O AP transita diretamente de q0 para q9 via q4 sem consumir nenhum símbolo.
