#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Simulador de Autômato de Pilha — Reconhecedor de Palíndromos sobre {a, b}"""

from collections import deque


class PDA:
    def __init__(self):
        self.states = {f'q{i}' for i in range(10)}
        self.sigma = {'a', 'b'}
        self.gamma = {'a', 'b', 'Z0'}
        self.q0 = 'q0'
        self.z0 = 'Z0'
        self.accept_states = {'q9'}

        self.delta = {
            # FASE 1 — q0: empilha símbolos
            ('q0', 'a', 'Z0'): [('q0', ('push', 'a'))],
            ('q0', 'b', 'Z0'): [('q0', ('push', 'b'))],
            ('q0', 'a', 'a'): [('q0', ('push', 'a'))],
            ('q0', 'a', 'b'): [('q0', ('push', 'a'))],
            ('q0', 'b', 'a'): [('q0', ('push', 'b'))],
            ('q0', 'b', 'b'): [('q0', ('push', 'b'))],

            # Não determinismo — adivinhar ponto médio (independente do topo)
            ('q0', '', 'Z0'): [('q4', ('nop', None)), ('q1', ('nop', None)), ('q2', ('nop', None)), ('q3', ('nop', None)), ('q7', ('nop', None))],
            ('q0', '', 'a'): [('q4', ('nop', None)), ('q1', ('nop', None)), ('q2', ('nop', None)), ('q3', ('nop', None)), ('q7', ('nop', None))],
            ('q0', '', 'b'): [('q4', ('nop', None)), ('q1', ('nop', None)), ('q2', ('nop', None)), ('q3', ('nop', None)), ('q7', ('nop', None))],

            # q4 — aceitação direta (cadeia vazia ou pilha já vazia no meio)
            ('q4', '', 'Z0'): [('q9', ('nop', None))],

            # FASE 2 — q1: desempilha comparando
            ('q1', 'a', 'a'): [('q1', ('pop', None))],
            ('q1', 'b', 'b'): [('q1', ('pop', None))],
            ('q1', '', 'Z0'): [('q9', ('nop', None))],

            # Erro de casamento → q5 (varredura até o fim)
            ('q1', 'a', 'b'): [('q5', ('nop', None))],
            ('q1', 'b', 'a'): [('q5', ('nop', None))],
            ('q1', 'a', 'Z0'): [('q5', ('nop', None))],
            ('q1', 'b', 'Z0'): [('q5', ('nop', None))],

            # q2 — consome meio ímpar 'a', depois desempilha casando em q1
            ('q2', 'a', 'Z0'): [('q1', ('nop', None))],
            ('q2', 'a', 'a'): [('q1', ('nop', None))],
            ('q2', 'a', 'b'): [('q1', ('nop', None))],

            # q3 — consome meio ímpar 'b', depois desempilha casando em q1
            ('q3', 'b', 'Z0'): [('q1', ('nop', None))],
            ('q3', 'b', 'a'): [('q1', ('nop', None))],
            ('q3', 'b', 'b'): [('q1', ('nop', None))],

            # q5/q6 — varredura pós-erro
            ('q5', 'a', 'Z0'): [('q6', ('nop', None))],
            ('q5', 'b', 'Z0'): [('q6', ('nop', None))],
            ('q5', 'a', 'a'): [('q6', ('nop', None))],
            ('q5', 'a', 'b'): [('q6', ('nop', None))],
            ('q5', 'b', 'a'): [('q6', ('nop', None))],
            ('q5', 'b', 'b'): [('q6', ('nop', None))],

            ('q6', 'a', 'Z0'): [('q6', ('nop', None))],
            ('q6', 'b', 'Z0'): [('q6', ('nop', None))],
            ('q6', 'a', 'a'): [('q6', ('nop', None))],
            ('q6', 'a', 'b'): [('q6', ('nop', None))],
            ('q6', 'b', 'a'): [('q6', ('nop', None))],
            ('q6', 'b', 'b'): [('q6', ('nop', None))],
            ('q6', '', 'Z0'): [('q8', ('nop', None))],
            ('q6', '', 'a'): [('q8', ('nop', None))],
            ('q6', '', 'b'): [('q8', ('nop', None))],

            # q7 — estado auxiliar de não determinismo
            ('q7', 'a', 'Z0'): [('q0', ('push', 'a'))],
            ('q7', 'b', 'Z0'): [('q0', ('push', 'b'))],
            ('q7', 'a', 'a'): [('q0', ('push', 'a'))],
            ('q7', 'a', 'b'): [('q0', ('push', 'a'))],
            ('q7', 'b', 'a'): [('q0', ('push', 'b'))],
            ('q7', 'b', 'b'): [('q0', ('push', 'b'))],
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

        passo = 0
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

            simbolo = entrada[pos] if pos < n else ''
            topo = pilha[-1] if pilha else self.z0

            # Transições com o símbolo lido
            trans_simbolo = self.get_transitions(estado, simbolo, topo)
            # ε-transições (não determinismo: pode adivinhar meio a qualquer momento)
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

        # Imprime rastreamento do caminho aceitante (últimos passos) ou rejeição
        if aceitante:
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
