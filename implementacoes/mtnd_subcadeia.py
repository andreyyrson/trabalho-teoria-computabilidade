
"""Simulador de MT Não Determinística — Reconhecedor de subcadeia 'aba' sobre {a, b}"""

from collections import deque


class NDTM:
    def __init__(self):
        self.states = {f'q{i}' for i in range(10)}
        self.sigma = {'a', 'b'}
        self.gamma = {'a', 'b', 'B'}
        self.blank = 'B'
        self.q0 = 'q0'
        self.qacc = 'q7'
        self.qrej = 'q8'

        # δ: (estado, símbolo) → conjunto de (novo_estado, símbolo_escrito, direcao)
        self.delta = {
            # q0 — varredura inicial com não determinismo em 'a'
            ('q0', 'a'): {('q0', 'a', 'R'), ('q1', 'a', 'R')},
            ('q0', 'b'): {('q0', 'b', 'R')},
            ('q0', 'B'): {('q8', 'B', 'R')},

            # q1 — leu 'a', espera 'b'
            ('q1', 'b'): {('q2', 'b', 'R')},
            ('q1', 'a'): {('q0', 'a', 'R'), ('q1', 'a', 'R')},
            ('q1', 'B'): {('q8', 'B', 'R')},

            # q2 — leu 'ab', espera 'a'
            ('q2', 'a'): {('q3', 'a', 'R')},
            ('q2', 'b'): {('q0', 'b', 'R')},
            ('q2', 'B'): {('q8', 'B', 'R')},

            # q3 — leu 'aba', encontrou! Varre restante ou aceita
            ('q3', 'a'): {('q4', 'a', 'R')},
            ('q3', 'b'): {('q4', 'b', 'R')},
            ('q3', 'B'): {('q7', 'B', 'R')},

            # q4 — varredura após encontrar 'aba'
            ('q4', 'a'): {('q4', 'a', 'R')},
            ('q4', 'b'): {('q4', 'b', 'R')},
            ('q4', 'B'): {('q7', 'B', 'R')},

            # q5, q6, q9 — estados auxiliares com transições próprias
            ('q5', 'a'): {('q0', 'a', 'R')},
            ('q5', 'b'): {('q0', 'b', 'R')},
            ('q5', 'B'): {('q8', 'B', 'R')},

            ('q6', 'a'): {('q0', 'a', 'R')},
            ('q6', 'b'): {('q0', 'b', 'R')},
            ('q6', 'B'): {('q8', 'B', 'R')},

            ('q9', 'a'): {('q4', 'a', 'R')},
            ('q9', 'b'): {('q4', 'b', 'R')},
            ('q9', 'B'): {('q7', 'B', 'R')},
        }

        # Transições extras para aumentar não determinismo e alcançar estados auxiliares
        self.delta[('q1', 'b')] = {('q2', 'b', 'R'), ('q5', 'b', 'R')}
        self.delta[('q2', 'a')] = {('q3', 'a', 'R'), ('q6', 'a', 'R')}
        self.delta[('q3', 'a')] = {('q4', 'a', 'R'), ('q9', 'a', 'R')}

    def get_transitions(self, state, symbol):
        return self.delta.get((state, symbol), set())

    def run(self, entrada: str) -> bool:
        fita = list(entrada) + [self.blank]
        n = len(entrada)

        print(f'Entrada: "{entrada}"\n')
        print("BFS — Árvore de configurações:\n")

        # Configuração: (estado, tuple(fita), posicao, caminho, nivel)
        fila = deque()
        fila.append((self.q0, tuple(fita), 0, [], 0))
        visitados = set()

        aceitante = None
        max_nivel = 0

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

            if nivel > max_nivel:
                max_nivel = nivel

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

                # Expande fita se necessário
                if nova_pos >= len(nova_fita):
                    nova_fita.append(self.blank)

                trans_str = f"({estado},{simbolo}) → ({novo_est},{escreve},{direcao})"
                novo_caminho = caminho + [(estado, simbolo, novo_est, escreve, direcao, nivel)]
                fila.append((novo_est, tuple(nova_fita), nova_pos, novo_caminho, nivel + 1))

        if aceitante:
            print("[Ramo aceitante encontrado!]")
            print("  ", end="")
            for i, (est, sym, novo_est, esc, direc, nivel) in enumerate(aceitante):
                if i == 0:
                    print(f"{est} →({sym})→ {novo_est}", end="")
                else:
                    print(f" →({sym})→ {novo_est}", end="")
            print()
            print("\nRESULTADO: ACEITA ✓  (subcadeia 'aba' encontrada)")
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
