#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Simulador de Autômato de Pilha (AP) — Reconhecedor de palíndromos sobre {a, b}.

Aceitação por estado final. A simulação é feita por BFS sobre configurações
(estado, posição na entrada, pilha), explorando o não determinismo do AP.

Papel de cada estado (todos são alcançáveis e necessários):
    q0  início — dispara a fase de empilhamento e trata a cadeia vazia.
    q1  empilhamento — lê a primeira metade e empilha cada símbolo.
    q2  hub de adivinhação não-determinística do ponto médio.
    q3  ramo de comprimento PAR — entra no casamento sem consumir símbolo central.
    q4  ramo de comprimento ÍMPAR com símbolo central 'a' (consome 1 símbolo).
    q5  ramo de comprimento ÍMPAR com símbolo central 'b' (consome 1 símbolo).
    q6  casamento — desempilha comparando com a segunda metade.
    q7  verificação de fundo — confirma que a pilha foi esvaziada (topo = Z0).
    q8  ACEITAÇÃO (estado final).
    q9  REJEIÇÃO (estado poço) — destino explícito de incompatibilidade de casamento.
"""

import sys
from collections import deque

# Garante saída UTF-8 mesmo em terminais Windows (cp1252), evitando
# UnicodeEncodeError ao imprimir os símbolos → e ✓ do rastreamento.
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


class PDA:
    def __init__(self):
        self.states = {f'q{i}' for i in range(10)}
        self.sigma = {'a', 'b'}
        self.gamma = {'a', 'b', 'Z0'}
        self.q0 = 'q0'
        self.z0 = 'Z0'
        self.accept_states = {'q8'}
        self.reject_state = 'q9'

        # δ: (estado, símbolo, topo_pilha) → [(novo_estado, ação)]
        # ação ∈ {('push', x), ('pop', None), ('nop', None)}; símbolo '' = ε.
        self.delta = {
            # q0 — início: ε-transição para a fase de empilhamento.
            ('q0', '', 'Z0'): [('q1', ('nop', None))],
            ('q0', '', 'a'): [('q1', ('nop', None))],
            ('q0', '', 'b'): [('q1', ('nop', None))],

            # q1 — empilhamento da primeira metade.
            ('q1', 'a', 'Z0'): [('q1', ('push', 'a'))],
            ('q1', 'a', 'a'): [('q1', ('push', 'a'))],
            ('q1', 'a', 'b'): [('q1', ('push', 'a'))],
            ('q1', 'b', 'Z0'): [('q1', ('push', 'b'))],
            ('q1', 'b', 'a'): [('q1', ('push', 'b'))],
            ('q1', 'b', 'b'): [('q1', ('push', 'b'))],
            # ε: a qualquer momento, adivinha que chegou ao ponto médio.
            ('q1', '', 'Z0'): [('q2', ('nop', None))],
            ('q1', '', 'a'): [('q2', ('nop', None))],
            ('q1', '', 'b'): [('q2', ('nop', None))],

            # q2 — hub de adivinhação do meio (fonte do não determinismo).
            ('q2', '', 'Z0'): [('q3', ('nop', None))],   # ramo PAR (ε)
            ('q2', '', 'a'): [('q3', ('nop', None))],
            ('q2', '', 'b'): [('q3', ('nop', None))],
            ('q2', 'a', 'Z0'): [('q4', ('nop', None))],  # ramo ÍMPAR central 'a'
            ('q2', 'a', 'a'): [('q4', ('nop', None))],
            ('q2', 'a', 'b'): [('q4', ('nop', None))],
            ('q2', 'b', 'Z0'): [('q5', ('nop', None))],  # ramo ÍMPAR central 'b'
            ('q2', 'b', 'a'): [('q5', ('nop', None))],
            ('q2', 'b', 'b'): [('q5', ('nop', None))],

            # q3/q4/q5 — entram no casamento (q6).
            ('q3', '', 'Z0'): [('q6', ('nop', None))],
            ('q3', '', 'a'): [('q6', ('nop', None))],
            ('q3', '', 'b'): [('q6', ('nop', None))],
            ('q4', '', 'Z0'): [('q6', ('nop', None))],
            ('q4', '', 'a'): [('q6', ('nop', None))],
            ('q4', '', 'b'): [('q6', ('nop', None))],
            ('q5', '', 'Z0'): [('q6', ('nop', None))],
            ('q5', '', 'a'): [('q6', ('nop', None))],
            ('q5', '', 'b'): [('q6', ('nop', None))],

            # q6 — casamento: desempilha quando o símbolo lido casa com o topo.
            ('q6', 'a', 'a'): [('q6', ('pop', None))],
            ('q6', 'b', 'b'): [('q6', ('pop', None))],
            # incompatibilidade → estado poço de rejeição.
            ('q6', 'a', 'b'): [('q9', ('nop', None))],
            ('q6', 'b', 'a'): [('q9', ('nop', None))],
            ('q6', 'a', 'Z0'): [('q9', ('nop', None))],
            ('q6', 'b', 'Z0'): [('q9', ('nop', None))],
            # pilha esvaziada → verificação de fundo.
            ('q6', '', 'Z0'): [('q7', ('nop', None))],

            # q7 — verificação de fundo: pilha vazia → aceita.
            ('q7', '', 'Z0'): [('q8', ('nop', None))],
        }

    def get_transitions(self, state, symbol, stack_top):
        return self.delta.get((state, symbol, stack_top), [])

    def run(self, entrada: str) -> bool:
        entrada = list(entrada)
        n = len(entrada)

        print(f'Entrada: "{ "".join(entrada) }"\n')

        # BFS sobre configurações: (estado, posicao, pilha, passos)
        fila = deque()
        fila.append((self.q0, 0, [self.z0], []))
        visitados = set()

        aceitante = None

        while fila:
            estado, pos, pilha, passos = fila.popleft()
            config = (estado, pos, tuple(pilha))

            if config in visitados:
                continue
            visitados.add(config)

            if estado in self.accept_states and pos == n:
                aceitante = passos
                break

            if estado == self.reject_state:
                continue

            simbolo = entrada[pos] if pos < n else ''
            topo = pilha[-1] if pilha else self.z0

            trans_simbolo = self.get_transitions(estado, simbolo, topo) if pos < n else []
            trans_epsilon = self.get_transitions(estado, '', topo)

            def processa(trans_list, consome):
                for novo_estado, acao in trans_list:
                    nova_pilha = pilha[:]
                    if acao[0] == 'push':
                        nova_pilha.append(acao[1])
                        operacao = f"empilha '{acao[1]}'"
                    elif acao[0] == 'pop':
                        if nova_pilha:
                            removido = nova_pilha.pop()
                            operacao = f"desempilha '{removido}'"
                        else:
                            operacao = "desempilha (pilha vazia)"
                    else:
                        operacao = "não altera"

                    sym_str = simbolo if simbolo else 'ε'
                    novo_passo = passos + [(estado, sym_str, topo, operacao, novo_estado, nova_pilha[:])]
                    nova_pos = pos + (1 if consome else 0)
                    fila.append((novo_estado, nova_pos, nova_pilha, novo_passo))

            processa(trans_simbolo, True)
            processa(trans_epsilon, False)

        if aceitante is not None:
            print("Rastreamento do caminho aceitante:")
            for i, (est, sym, topo, op, novo_est, pilha) in enumerate(aceitante, 1):
                pilha_str = '[' + ', '.join(pilha) + ']' if pilha else '[]'
                print(f"Passo {i}: {est}  lê='{sym}'  topo='{topo}'  → {op}  → {novo_est}  | pilha: {pilha_str}")
            print("\nRESULTADO: ACEITA ✓")
            return True
        else:
            print("Nenhum caminho levou à aceitação.")
            print("\nRESULTADO: REJEITA ✗")
            return False


if __name__ == '__main__':
    pda = PDA()
    testes = [
        ('aba', True),
        ('abba', True),
        ('aabaa', True),
        ('ab', False),
        ('abb', False),
        ('', True),
    ]

    for entrada, esperado in testes:
        print("=" * 60)
        resultado = pda.run(entrada)
        assert resultado == esperado, f"Falha em '{entrada}': esperado {esperado}, obteve {resultado}"
        print()
