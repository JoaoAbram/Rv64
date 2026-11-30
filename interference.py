"""Construção do grafo de interferência a partir dos LRs globais."""

import ir as I
from ir import defs


def build_interference(cfg, points, ranges):
    # Garante que todos os LRs (inclusive isolados e definições mortas) sejam chaves do grafo
    graph = {lr: set() for lr in set(ranges.values())}

    def add_edge(u, v):
        if u != v:
            graph[u].add(v)
            graph[v].add(u)

    # Forma uma clique entre os LRs vivos na entrada da função
    if cfg.entry is not None:
        entry_i = cfg.blocks[cfg.entry].start
        entry_lrs = list({ranges[(entry_i, "before", v)] for v in points.before[entry_i]})
        for idx1 in range(len(entry_lrs)):
            for idx2 in range(idx1 + 1, len(entry_lrs)):
                add_edge(entry_lrs[idx1], entry_lrs[idx2])

    # Conecta cada definição aos LRs vivos após a instrução (com exceção da fonte em Move)
    for i, instr in enumerate(cfg.function.instructions):
        instr_defs = defs(instr)
        if not instr_defs:
            continue

        move_src_lr = (
            ranges.get((i, "before", instr.src))
            if isinstance(instr, I.Move)
            else None
        )

        for d in instr_defs:
            def_lr = ranges[(i, "after", d)]
            for v in points.after[i]:
                live_lr = ranges[(i, "after", v)]
                if live_lr == def_lr:
                    continue
                if move_src_lr is not None and live_lr == move_src_lr:
                    continue
                add_edge(def_lr, live_lr)

    return graph