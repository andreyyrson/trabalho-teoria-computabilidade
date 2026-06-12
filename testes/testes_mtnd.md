# Testes — MT Não Determinística (Subcadeia 'aba' sobre {a, b})

Aceitação por estado `qacc` (`q7`). A máquina marca a ocorrência na fita
(`a→X`, `b→Y`, `a→Z`), varre até o branco à direita, retorna à esquerda e
confirma o marcador `Z` antes de aceitar. Simulação por BFS sobre a árvore de
configurações `(estado, fita, posição da cabeça)`.

Notação do rastreamento: `→(lido/escrito,direção)→`.

## Tabela de Casos de Teste

| #  | Entrada  | Esperado | Obtido    | Justificativa                                   |
|----|----------|----------|-----------|-------------------------------------------------|
| T1 | `aba`    | ACEITA   | ACEITA ✓  | `aba` na posição 0 (caso mínimo)                |
| T2 | `abaab`  | ACEITA   | ACEITA ✓  | `aba` no início, com sufixo                     |
| T3 | `baaba`  | ACEITA   | ACEITA ✓  | `aba` no interior (posições 2–4); exige varredura |
| T4 | `bbb`    | REJEITA  | REJEITA ✗ | Sem nenhum `a`                                  |
| T5 | `aab`    | REJEITA  | REJEITA ✗ | Contém `aab`, não `aba` (fronteira)             |
| T6 | `ab`     | REJEITA  | REJEITA ✗ | Curta demais para conter `aba` (fronteira)      |

Os seis casos cobrem aceitos, rejeitados e fronteiras (`aab` quase casa; `ab` é
curta demais), atendendo ao mínimo de três entradas exigido pela lauda. Todos
são verificados por `assert` em `implementacoes/mtnd_subcadeia.py`.

---

## Rastreamento do ramo aceitante

### T1 — `aba` (ACEITA)

```
q0 →(a/X,R)→ q1 →(b/Y,R)→ q2 →(a/Z,R)→ q3 →(B/B,L)→ q4
   →(Z/Z,L)→ q4 →(Y/Y,L)→ q4 →(X/X,L)→ q4 →(B/B,R)→ q5
   →(X/X,R)→ q6 →(Y/Y,R)→ q6 →(Z/Z,R)→ q7   → ACEITA ✓
```

Fita evolui de `a b a` para `X Y Z`: marca o padrão (`q0→q1→q2→q3`), varre até o
branco, retorna à esquerda (`q4`), reposiciona (`q5`) e confirma o marcador `Z` (`q6→q7`).

### T2 — `abaab` (ACEITA)

```
q0 →(a/X,R)→ q1 →(b/Y,R)→ q2 →(a/Z,R)→ q3 →(a/a,R)→ q3 →(b/b,R)→ q3 →(B/B,L)→ q4
   →(b/b,L)→ q4 →(a/a,L)→ q4 →(Z/Z,L)→ q4 →(Y/Y,L)→ q4 →(X/X,L)→ q4 →(B/B,R)→ q5
   →(X/X,R)→ q6 →(Y/Y,R)→ q6 →(Z/Z,R)→ q7   → ACEITA ✓
```

O padrão é marcado no prefixo `aba`; `q3` varre o sufixo `ab` restante antes do retorno.

### T3 — `baaba` (ACEITA)

```
q0 →(b/b,R)→ q0 →(a/a,R)→ q0 →(a/X,R)→ q1 →(b/Y,R)→ q2 →(a/Z,R)→ q3 →(B/B,L)→ q4
   →(Z/Z,L)→ q4 →(Y/Y,L)→ q4 →(X/X,L)→ q4 →(a/a,L)→ q4 →(b/b,L)→ q4 →(B/B,R)→ q5
   →(b/b,R)→ q6 →(a/a,R)→ q6 →(X/X,R)→ q6 →(Y/Y,R)→ q6 →(Z/Z,R)→ q7   → ACEITA ✓
```

Caso não trivial: `q0` varre o prefixo `ba`, e o **não determinismo** escolhe iniciar
a marcação exatamente no `a` da posição 2 (descartando o `a` da posição 1, cujo ramo
falharia em `q1` por ler `a` em vez de `b`).

### T4 — `bbb` (REJEITA)

`q0` não encontra nenhum `a` para iniciar a marcação e atinge o branco → `q8` (qrej).
Único ramo possível, rejeita.

```
RESULTADO: REJEITA ✗
```

### T5 — `aab` (REJEITA)

Todo ramo que marca um `a` falha: marcando a posição 0, `q1` lê `a` (esperava `b`) → `q8`;
marcando a posição 1, `q1` lê `b` → `q2`, mas `q2` lê o branco (esperava `a`) → `q8`.
Nenhum ramo confirma o padrão.

```
RESULTADO: REJEITA ✗
```

### T6 — `ab` (REJEITA)

Marcando a posição 0: `q1` lê `b` → `q2`; `q2` lê o branco → `q8`. Entrada curta
demais para completar `aba`. Rejeita.

```
RESULTADO: REJEITA ✗
```

---

## Como reproduzir

```bash
python implementacoes/mtnd_subcadeia.py
```

O script imprime o ramo aceitante (ou a constatação de rejeição) de cada caso e
valida os 6 resultados via `assert`. Saída em UTF-8 garantida também no Windows.
