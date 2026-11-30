"""Construção dos LRs globais da função via componentes conexos."""

from ir import VReg, defs


def build_live_ranges(cfg, points):
    instructions = cfg.function.instructions
    parent = {}

    # Funções auxiliares de Union-Find para agrupar pontos conexos
    def add_point(pt):
        if pt not in parent:
            parent[pt] = pt

    def find(pt):
        while parent[pt] != pt:
            parent[pt] = parent[parent[pt]]
            pt = parent[pt]
        return pt

    def union(pt1, pt2):
        r1 = find(pt1)
        r2 = find(pt2)
        if r1 != r2:
            parent[r2] = r1

    # Registra todos os pontos vivos ("before" e "after") e definições mortas
    for i, instr in enumerate(instructions):
        for v in points.before[i]:
            add_point((i, "before", v))
        for v in points.after[i]:
            add_point((i, "after", v))
        for d in defs(instr):
            add_point((i, "after", d))

    # Conecta "before" e "after" da mesma instrução quando o VReg não é redefinido
    for i, instr in enumerate(instructions):
        instr_defs = set(defs(instr))
        for v in points.before[i] & points.after[i]:
            if v not in instr_defs:
                union((i, "before", v), (i, "after", v))

    # Conecta a saída de uma instrução à entrada da próxima (dentro do bloco e nas arestas do CFG)
    for b_id, block in cfg.blocks.items():
        for i in range(block.start, block.stop - 1):
            for v in points.after[i] & points.before[i + 1]:
                union((i, "after", v), (i + 1, "before", v))

        last_i = block.stop - 1
        for succ_id in block.successors:
            first_j = cfg.blocks[succ_id].start
            for v in points.after[last_i] & points.before[first_j]:
                union((last_i, "after", v), (first_j, "before", v))

    # Cria um objeto VReg (LR) único para cada componente conexo encontrado
    owner = cfg.function.function
    root_to_lr = {}
    ranges = {}
    next_id = 0

    for pt in parent:
        root = find(pt)
        if root not in root_to_lr:
            root_to_lr[root] = VReg(owner, next_id)
            next_id += 1
        ranges[pt] = root_to_lr[root]

    return ranges