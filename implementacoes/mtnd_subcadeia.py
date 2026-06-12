#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Simulador de MT Não Determinística (MTND) — reconhece strings que contêm a
subcadeia 'aba' sobre {a, b}.

A máquina não apenas detecta o padrão: ela o **marca** na fita (X, Y, Z),
varre até o branco à direita, **retorna** à esquerda e percorre novamente a fita
**confirmando** o marcador antes de aceitar. O uso explícito da fita (escrita de
símbolos) e do movimento bidirecional da cabeça é o que justifica uma Máquina de
Turing em vez de um autômato finito ou de pilha.

Papel de cada estado (todos alcançáveis e necessários):
    q0  varredura inicial; ao ler 'a', ramifica de forma não-determinística:
        continuar varrendo OU marcar este 'a' como início de um candidato a 'aba'.
    q1  marcou o 1º 'a' (como X); espera 'b'.
    q2  casou 'ab' (marcado X Y); espera 'a'.
    q3  casou 'aba' (marcado X Y Z); padrão encontrado — varre até o fim da fita.
    q4  retorno: varre para a esquerda até o branco inicial.
    q5  reposiciona-se sobre o primeiro símbolo da fita.
    q6  confirmação: varre à direita procurando o marcador Z; ao achá-lo, aceita.
    q7  ACEITAÇÃO (qacc).
    q8  REJEIÇÃO (qrej).
"""

import sys
from collections import deque

# Saída UTF-8 também em terminais Windows (cp1252).
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


class NDTM:
    def __init__(self):
        self.states = {f'q{i}' for i in range(9)}
        self.sigma = {'a', 'b'}
        self.gamma = {'a', 'b', 'X', 'Y', 'Z', 'B'}
        self.blank = 'B'
        self.q0 = 'q0'
        self.qacc = 'q7'
        self.qrej = 'q8'

        # δ: (estado, símbolo) → conjunto de (novo_estado, símbolo_escrito, direção)
        # O retorno como `set` representa o não determinismo.
        self.delta = {
            # q0 — varredura; não determinismo ao ler 'a'.
            ('q0', 'a'): {('q0', 'a', 'R'), ('q1', 'X', 'R')},
            ('q0', 'b'): {('q0', 'b', 'R')},
            ('q0', 'B'): {('q8', 'B', 'R')},          # fim sem candidato → rejeita

            # q1 — marcou 1º 'a'; espera 'b'.
            ('q1', 'b'): {('q2', 'Y', 'R')},
            ('q1', 'a'): {('q8', 'a', 'R')},
            ('q1', 'B'): {('q8', 'B', 'R')},

            # q2 — casou 'ab'; espera 'a'.
            ('q2', 'a'): {('q3', 'Z', 'R')},
            ('q2', 'b'): {('q8', 'b', 'R')},
            ('q2', 'B'): {('q8', 'B', 'R')},

            # q3 — 'aba' encontrado; varre até o branco à direita.
            ('q3', 'a'): {('q3', 'a', 'R')},
            ('q3', 'b'): {('q3', 'b', 'R')},
            ('q3', 'X'): {('q3', 'X', 'R')},
            ('q3', 'Y'): {('q3', 'Y', 'R')},
            ('q3', 'Z'): {('q3', 'Z', 'R')},
            ('q3', 'B'): {('q4', 'B', 'L')},

            # q4 — retorno à esquerda até o branco inicial.
            ('q4', 'a'): {('q4', 'a', 'L')},
            ('q4', 'b'): {('q4', 'b', 'L')},
            ('q4', 'X'): {('q4', 'X', 'L')},
            ('q4', 'Y'): {('q4', 'Y', 'L')},
            ('q4', 'Z'): {('q4', 'Z', 'L')},
            ('q4', 'B'): {('q5', 'B', 'R')},          # chegou ao branco esquerdo

            # q5 — reposiciona sobre o primeiro símbolo e inicia a confirmação.
            ('q5', 'a'): {('q6', 'a', 'R')},
            ('q5', 'b'): {('q6', 'b', 'R')},
            ('q5', 'X'): {('q6', 'X', 'R')},
            ('q5', 'Y'): {('q6', 'Y', 'R')},
            ('q5', 'Z'): {('q6', 'Z', 'R')},

            # q6 — confirmação: procura o marcador Z; ao achá-lo, aceita.
            ('q6', 'a'): {('q6', 'a', 'R')},
            ('q6', 'b'): {('q6', 'b', 'R')},
            ('q6', 'X'): {('q6', 'X', 'R')},
            ('q6', 'Y'): {('q6', 'Y', 'R')},
            ('q6', 'Z'): {('q7', 'Z', 'R')},          # marcador presente → aceita
            ('q6', 'B'): {('q8', 'B', 'R')},          # sem marcador → rejeita
        }

    def get_transitions(self, state, symbol):
        return self.delta.get((state, symbol), set())

    def run(self, entrada: str) -> bool:
        fita = list(entrada) + [self.blank]

        print(f'Entrada: "{entrada}"\n')
        print("BFS — Árvore de configurações:\n")

        # Configuração: (estado, tuple(fita), posicao, caminho, nivel)
        fila = deque()
        fila.append((self.q0, tuple(fita), 0, [], 0))
        visitados = set()

        aceitante = None

        while fila:
            estado, fita_t, pos, caminho, nivel = fila.popleft()
            config = (estado, fita_t, pos)

            if config in visitados:
                continue
            visitados.add(config)

            if estado == self.qacc:
                aceitante = caminho
                break

            if estado == self.qrej:
                continue

            simbolo = fita_t[pos] if pos < len(fita_t) else self.blank
            transicoes = self.get_transitions(estado, simbolo)

            for novo_est, escreve, direcao in transicoes:
                nova_fita = list(fita_t)
                if pos < len(nova_fita):
                    nova_fita[pos] = escreve
                else:
                    nova_fita.append(escreve)

                nova_pos = pos + (1 if direcao == 'R' else -1)
                if nova_pos < 0:
                    nova_pos = 0
                    nova_fita = [self.blank] + nova_fita

                if nova_pos >= len(nova_fita):
                    nova_fita.append(self.blank)

                novo_caminho = caminho + [(estado, simbolo, novo_est, escreve, direcao, nivel)]
                fila.append((novo_est, tuple(nova_fita), nova_pos, novo_caminho, nivel + 1))

        if aceitante is not None:
            print("[Ramo aceitante encontrado!]")
            print("  ", end="")
            for i, (est, sym, novo_est, esc, direc, nivel) in enumerate(aceitante):
                seta = f"→({sym}/{esc},{direc})→"
                if i == 0:
                    print(f"{est} {seta} {novo_est}", end="")
                else:
                    print(f" {seta} {novo_est}", end="")
            print()
            print("\nRESULTADO: ACEITA ✓  (subcadeia 'aba' encontrada e confirmada)")
            return True
        else:
            print("Nenhum ramo aceitante encontrado.")
            print("\nRESULTADO: REJEITA ✗  (subcadeia 'aba' não encontrada)")
            return False


if __name__ == '__main__':
    ndtm = NDTM()
    testes = [
        ('aba', True),
        ('abaab', True),
        ('baaba', True),
        ('bbb', False),
        ('aab', False),
        ('ab', False),
    ]

    for entrada, esperado in testes:
        print("=" * 60)
        resultado = ndtm.run(entrada)
        assert resultado == esperado, f"Falha em '{entrada}': esperado {esperado}, obteve {resultado}"
        print()
