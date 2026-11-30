"""Alocação de registradores por coloração de grafo (simplify/select)."""

from backend_api import REGISTERS


def allocate(graph, registers=REGISTERS, *, trace=None):
    registers = tuple(registers)
    k = len(registers)

    # Copia o grafo para remover nós sem alterar as adjacências originais
    residual = {u: set(neighbors) for u, neighbors in graph.items()}
    stack = []

    # Fase Simplify: remove nós de grau < K; se não houver, escolhe candidato a spill (maior grau)
    while residual:
        low_node = None
        for node, neighbors in residual.items():
            if len(neighbors) < k:
                low_node = node
                break

        if low_node is not None:
            chosen = low_node
            is_potential_spill = False
        else:
            chosen = max(residual, key=lambda n: len(residual[n]))
            is_potential_spill = True

        # Registra a remoção no coletor opcional usado pelos testes
        if trace is not None:
            trace.append((chosen, is_potential_spill))

        stack.append(chosen)
        for neighbor in residual.pop(chosen):
            residual[neighbor].discard(chosen)

    # Fase Select: desempilha e atribui a primeira cor livre (ou None se houver spill real)
    allocation = {}
    while stack:
        node = stack.pop()
        used_colors = {
            allocation[neighbor]
            for neighbor in graph[node]
            if neighbor in allocation and allocation[neighbor] is not None
        }
        chosen_reg = None
        for reg in registers:
            if reg not in used_colors:
                chosen_reg = reg
                break
        allocation[node] = chosen_reg

    return allocation