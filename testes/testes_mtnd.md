# Testes — MT Não Determinística (Subcadeia 'aba' sobre {a, b})

## Tabela de Casos de Teste

| # | Entrada | Esperado | Resultado | Justificativa |
|---|---------|----------|-----------|---------------|
| T1 | `aba` | ACEITA | ACEITA ✓ | É exatamente 'aba' |
| T2 | `abaab` | ACEITA | ACEITA ✓ | 'aba' no início |
| T3 | `baaba` | ACEITA | ACEITA ✓ | 'aba' a partir da posição 2 |
| T4 | `bbb` | REJEITA | REJEITA ✗ | Sem 'aba' |
| T5 | `aab` | REJEITA | REJEITA ✗ | 'aa' não forma 'aba' |
| T6 | `ab` | REJEITA | REJEITA ✗ | Cadeia curta demais |

---

## Árvore BFS por Caso

### T1 — `aba` (ACEITA)

```
Entrada: "aba"

BFS — Árvore de configurações:

[Nível 0] Config: (q0, ['a','b','a'], pos=0)
  ├─ Transição: (q0,a) → (q0,a,R)  [continua varrendo]
  └─ Transição: (q0,a) → (q1,a,R)  [inicia match 'aba']
       └─ [Nível 1] Config: (q1, fita, pos=1)
            ├─ Transição: (q1,b) → (q2,b,R)
            │    └─ [Nível 2] Config: (q2, fita, pos=2)
            │         └─ Transição: (q2,a) → (q3,a,R)
            │              └─ [Nível 3] Config: (q3, fita, pos=3)
            │                   └─ Transição: (q3,B) → (q7,B,R)
            │                        └─ ACEITA
            └─ ... (outros ramos morrem)

[Ramo aceitante encontrado!]
  q0 →(a)→ q1 →(b)→ q2 →(a)→ q3 →(B)→ q7

RESULTADO: ACEITA ✓  (subcadeia 'aba' encontrada)
```

**Explicação:** O ramo de casamento encontra 'aba' exatamente na entrada. O ramo de varredura morre ao tentar avançar além do fim.

---

### T2 — `abaab` (ACEITA)

```
Entrada: "abaab"

BFS — Árvore de configurações:

[Nível 0] Config: (q0, ['a','b','a','a','b'], pos=0)
  ├─ Transição: (q0,a) → (q0,a,R)  [continua]
  └─ Transição: (q0,a) → (q1,a,R)  [inicia match]
       └─ [Nível 1] Config: (q1, fita, pos=1)
            └─ Transição: (q1,b) → (q2,b,R)
                 └─ [Nível 2] Config: (q2, fita, pos=2)
                      └─ Transição: (q2,a) → (q3,a,R)
                           └─ [Nível 3] Config: (q3, fita, pos=3)
                                ├─ Transição: (q3,a) → (q4,a,R)
                                │    └─ [Nível 4] Config: (q4, fita, pos=4)
                                │         └─ Transição: (q4,b) → (q4,b,R)
                                │              └─ [Nível 5] Config: (q4, fita, pos=5)
                                │                   └─ Transição: (q4,B) → (q7,B,R)
                                │                        └─ ACEITA
                                └─ Transição: (q3,a) → (q9,a,R)
                                     └─ ... (também aceita)

[Ramo aceitante encontrado!]
  q0 →(a)→ q1 →(b)→ q2 →(a)→ q3 →(a)→ q9 →(b)→ q4 →(B)→ q7

RESULTADO: ACEITA ✓  (subcadeia 'aba' encontrada)
```

**Explicação:** 'aba' é encontrada nas três primeiras posições. Após q3, a MTND varre o restante da fita até o branco e aceita.

---

### T3 — `baaba` (ACEITA)

```
Entrada: "baaba"

BFS — Árvore de configurações:

[Nível 0] Config: (q0, ['b','a','a','b','a'], pos=0)
  └─ Transição: (q0,b) → (q0,b,R)  [só avança]
       └─ [Nível 1] Config: (q0, fita, pos=1)
            ├─ Transição: (q0,a) → (q0,a,R)  [continua varrendo]
            └─ Transição: (q0,a) → (q1,a,R)  [inicia match]
                 └─ [Nível 2] Config: (q1, fita, pos=2)
                      ├─ Transição: (q1,a) → (q0,a,R)  [falha, recomeça]
                      └─ Transição: (q1,a) → (q1,a,R)  [tenta match 'a' novamente]
                           └─ [Nível 3] Config: (q1, fita, pos=3)
                                └─ Transição: (q1,b) → (q2,b,R)
                                     └─ [Nível 4] Config: (q2, fita, pos=4)
                                          └─ Transição: (q2,a) → (q3,a,R)
                                               └─ [Nível 5] Config: (q3, fita, pos=5)
                                                    └─ Transição: (q3,B) → (q7,B,R)
                                                         └─ ACEITA

[Ramo aceitante encontrado!]
  q0 →(b)→ q0 →(a)→ q1 →(a)→ q1 →(b)→ q2 →(a)→ q3 →(B)→ q7

RESULTADO: ACEITA ✓  (subcadeia 'aba' encontrada)
```

**Explicação:** A subcadeia 'aba' começa na posição 2 (índice 1). O não determinismo tenta casar em 'a' (pos 1), falha, recomeça em 'a' (pos 2), e finalmente encontra 'aba'.

---

### T4 — `bbb` (REJEITA)

```
Entrada: "bbb"

BFS — Árvore de configurações:

[Nível 0] Config: (q0, ['b','b','b'], pos=0)
  └─ Transição: (q0,b) → (q0,b,R)
       └─ [Nível 1] Config: (q0, fita, pos=1)
            └─ Transição: (q0,b) → (q0,b,R)
                 └─ [Nível 2] Config: (q0, fita, pos=2)
                      └─ Transição: (q0,b) → (q0,b,R)
                           └─ [Nível 3] Config: (q0, fita, pos=3)
                                └─ Transição: (q0,B) → (q8,B,R)
                                     └─ REJEITA

Nenhum ramo aceitante encontrado.

RESULTADO: REJEITA ✗  (subcadeia 'aba' não encontrada)
```

**Explicação:** Como a entrada só contém `'b'`, nunca ocorre o não determinismo em `'a'` que inicia o casamento de 'aba'. A máquina varre até o fim e rejeita.

---

### T5 — `aab` (REJEITA)

```
Entrada: "aab"

BFS — Árvore de configurações:

[Nível 0] Config: (q0, ['a','a','b'], pos=0)
  ├─ Transição: (q0,a) → (q0,a,R)  [continua]
  └─ Transição: (q0,a) → (q1,a,R)  [inicia match]
       └─ [Nível 1] Config: (q1, fita, pos=1)
            ├─ Transição: (q1,a) → (q0,a,R)  [falha, recomeça]
            └─ Transição: (q1,a) → (q1,a,R)  [tenta match 'a']
                 └─ [Nível 2] Config: (q1, fita, pos=2)
                      └─ Transição: (q1,b) → (q2,b,R)
                           └─ [Nível 3] Config: (q2, fita, pos=3)
                                └─ Transição: (q2,B) → (q8,B,R)
                                     └─ REJEITA

Nenhum ramo aceitante encontrado.

RESULTADO: REJEITA ✗  (subcadeia 'aba' não encontrada)
```

**Explicação:** O casamento falha porque após 'aab', o terceiro símbolo é 'b' mas o esperado após 'ab' em 'aba' é 'a'. O ramo de varredura também morre no fim da fita.

---

### T6 — `ab` (REJEITA)

```
Entrada: "ab"

BFS — Árvore de configurações:

[Nível 0] Config: (q0, ['a','b'], pos=0)
  ├─ Transição: (q0,a) → (q0,a,R)  [continua]
  └─ Transição: (q0,a) → (q1,a,R)  [inicia match]
       └─ [Nível 1] Config: (q1, fita, pos=1)
            └─ Transição: (q1,b) → (q2,b,R)
                 └─ [Nível 2] Config: (q2, fita, pos=2)
                      └─ Transição: (q2,B) → (q8,B,R)
                           └─ REJEITA

Nenhum ramo aceitante encontrado.

RESULTADO: REJEITA ✗  (subcadeia 'aba' não encontrada)
```

**Explicação:** A string é curta demais para conter 'aba'. Após iniciar o casamento em 'a' e ler 'b', a fita acaba antes de encontrar o último 'a'.
