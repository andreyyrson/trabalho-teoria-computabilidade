# Simuladores de Computabilidade — AV2

**Disciplina:** Teoria da Computabilidade — Máquinas Universais, Turing e λ-Cálculo
**Turma:** CC5NA — Ciência da Computação
**Instituição:** CESUPA — Escola de Negócios, Tecnologia e Inovação
**Professor:** Daniel Leal Souza — Semestre: 01/2026

### Integrantes da equipe

- Felipe Brazão
- Felipe Liborio
- Gabriel Coelho
- Andrey de Matos

Equipe de 4 integrantes → 2 máquinas/modelos distintos, conforme exigido pela lauda.

### Máquinas/modelos escolhidos (Seção 3 da lauda)

- **Opção 9 — Autômato de Pilha (AP):** reconhecedor de palíndromos sobre `{a, b}`.
- **Opção 4 — Máquina de Turing Não Determinística (MTND):** reconhecedor de strings que contêm a subcadeia `aba` sobre `{a, b}`.

Os dois resolvem **problemas computacionais distintos**: o AP verifica uma
**propriedade global** (simetria da cadeia inteira); a MTND verifica uma
**propriedade local** (existência de um padrão). Não são variações do mesmo
problema com troca de notação.

---

## Problemática

Este projeto implementa dois modelos computacionais exigidos pela AV2, simulando
o **formalismo de forma explícita** — estados, transições e estruturas de dados
(pilha para o AP, fita para a MTND) — **sem** usar funções prontas do Python que
resolvam o problema diretamente (como `'aba' in w` ou `w == w[::-1]`).

### Por que cada modelo (justificativa de modelagem)

**AP para palíndromos.** Um palíndromo é uma cadeia igual à sua leitura inversa
(`w = wᴿ`). Autômatos Finitos **não** reconhecem essa linguagem — não têm memória
para guardar a primeira metade. O AP usa a **pilha** como memória auxiliar:
empilha a primeira metade e, após adivinhar o ponto médio via **não determinismo**,
desempilha comparando com a segunda metade. O não determinismo é essencial porque
o AP não pode contar o tamanho da entrada para localizar o meio.

**MTND para subcadeia `aba`.** Em cada `a` lido, a máquina **ramifica**: ou continua
varrendo, ou aposta que ali começa uma ocorrência de `aba`. Se algum ramo confirmar
o padrão, a máquina aceita. Além de detectar, a MTND **escreve na fita** (marca o
padrão com `X Y Z`) e usa **movimento bidirecional** da cabeça para retornar e
confirmar — capacidades que um AF ou AP não possuem, justificando o uso de uma
Máquina de Turing.

---

## O que o código faz

### `implementacoes/ap_palindromo.py` — Autômato de Pilha

Classe `PDA`, aceitação por **estado final**, simulação por **BFS sobre
configurações** `(estado, posição, pilha)`.

Formalização: `AP = (Q, Σ, Γ, δ, q0, Z0, F)`

| Componente | Valor |
|---|---|
| `Q` | `{q0, …, q9}` (10 estados) |
| `Σ` | `{a, b}` |
| `Γ` | `{a, b, Z0}` |
| `q0` | estado inicial |
| `Z0` | símbolo de fundo de pilha |
| `F` | `{q8}` (aceitação) |

**Papel de cada estado** (todos alcançáveis e necessários — sem estados de enchimento):

| Estado | Papel |
|---|---|
| `q0` | início — dispara o empilhamento e trata a cadeia vazia |
| `q1` | empilhamento da primeira metade |
| `q2` | hub de adivinhação não-determinística do ponto médio |
| `q3` | ramo de comprimento **par** (sem símbolo central) |
| `q4` | ramo **ímpar** com símbolo central `a` |
| `q5` | ramo **ímpar** com símbolo central `b` |
| `q6` | casamento — desempilha comparando com a segunda metade |
| `q7` | verificação de fundo (pilha esvaziada, topo `Z0`) |
| `q8` | **aceitação** |
| `q9` | **rejeição** (estado poço — destino de incompatibilidade) |

**Testes (`assert`):** `aba`→aceita, `abba`→aceita, `aabaa`→aceita, `ab`→rejeita,
`abb`→rejeita, `ε`→aceita.

### `implementacoes/mtnd_subcadeia.py` — MT Não Determinística

Classe `NDTM`, aceitação por estado `qacc`, simulação por **BFS sobre a árvore de
configurações** `(estado, fita, posição da cabeça)`.

Formalização: `MTND = (Q, Σ, Γ, δ, q0, B, qacc, qrej)`

| Componente | Valor |
|---|---|
| `Q` | `{q0, …, q8}` (9 estados) |
| `Σ` | `{a, b}` |
| `Γ` | `{a, b, X, Y, Z, B}` |
| `B` | símbolo branco |
| `q0` | estado inicial |
| `qacc` | `q7` (aceitação) |
| `qrej` | `q8` (rejeição) |

**Papel de cada estado:**

| Estado | Papel |
|---|---|
| `q0` | varredura inicial; ao ler `a`, ramifica (continuar OU marcar início) |
| `q1` | marcou 1º `a` (como `X`); espera `b` |
| `q2` | casou `ab` (marcado `X Y`); espera `a` |
| `q3` | casou `aba` (marcado `X Y Z`); varre até o fim da fita |
| `q4` | retorno: varre à esquerda até o branco inicial |
| `q5` | reposiciona-se sobre o primeiro símbolo |
| `q6` | confirmação: procura o marcador `Z`; ao achá-lo, aceita |
| `q7` | **aceitação** (qacc) |
| `q8` | **rejeição** (qrej) |

**Testes (`assert`):** `aba`→aceita, `abaab`→aceita, `baaba`→aceita, `bbb`→rejeita,
`aab`→rejeita, `ab`→rejeita.

---

## Como executar

Requer **Python 3.7+** (sem bibliotecas externas). Os scripts já configuram a
saída para UTF-8, então rodam corretamente também no terminal padrão do Windows.

```bash
# Autômato de Pilha — reconhece palíndromos
python implementacoes/ap_palindromo.py

# MT Não Determinística — reconhece subcadeia 'aba'
python implementacoes/mtnd_subcadeia.py
```

Cada script imprime o rastreamento passo a passo e verifica os 6 casos de teste
via `assert` (o programa falha se algum resultado divergir do esperado).

---

## Estrutura do repositório

```
.
├── README.md                          # Este arquivo (inclui declaração de uso de IA)
├── docs/
│   └── documentacao_tecnica.pdf         # Documentação técnica em PDF
├── slides/
│   └── seminario_av2.pptx               # Deck do seminário (10 slides)
├── implementacoes/
│   ├── ap_palindromo.py                 # Simulador do AP
│   └── mtnd_subcadeia.py                # Simulador da MTND
└── testes/
    ├── testes_ap.md                     # Casos de teste do AP com rastreamentos
    └── testes_mtnd.md                   # Casos de teste da MTND com rastreamentos
```

---

## Declaração de uso de IA

A equipe utilizou uma ferramenta de IA apenas como apoio pontual — para auxiliar
na organização do texto da documentação e na revisão dos rastreamentos de
execução. A formalização dos modelos, a lógica das transições e a implementação
dos simuladores foram estudadas, revisadas e compreendidas por todos os
integrantes, que são capazes de explicá-las durante a arguição.

---

## Referências

1. DIVERIO, Tiarajú Asmuz; MENEZES, Paulo Blauth. **Teoria da Computação: Máquinas Universais e Computabilidade**. 3. ed. Porto Alegre: Bookman, 2011.
2. MENEZES, Paulo Blauth. **Linguagens Formais e Autômatos**. 6. ed. Porto Alegre: Bookman, 2011.
3. JFLAP — documentação oficial. Disponível em: https://www.jflap.org
