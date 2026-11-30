from ir import defs, uses
from backend_api import InstructionLiveness, Liveness


def solve_liveness(cfg):
    instructions = cfg.function.instructions
    block_use = {}
    block_def = {}

    # Calcula os conjuntos USE(B) e DEF(B) percorrendo cada bloco de cima para baixo
    for b_id, block in cfg.blocks.items():
        use_b = set()
        def_b = set()
        for i in range(block.start, block.stop):
            instr = instructions[i]
            for u in uses(instr):
                if u not in def_b:
                    use_b.add(u)
            for d in defs(instr):
                def_b.add(d)
        block_use[b_id] = use_b
        block_def[b_id] = def_b

    # Inicializa LIVEIN e LIVEOUT vazios para todos os blocos
    live_in = {b_id: set() for b_id in cfg.blocks}
    live_out = {b_id: set() for b_id in cfg.blocks}

    # Itera as equações de fluxo de dados até atingir o ponto fixo
    changed = True
    while changed:
        changed = False
        for b_id, block in cfg.blocks.items():
            new_out = set()
            for succ_id in block.successors:
                new_out.update(live_in[succ_id])
            new_in = block_use[b_id] | (new_out - block_def[b_id])

            if new_out != live_out[b_id] or new_in != live_in[b_id]:
                live_out[b_id] = new_out
                live_in[b_id] = new_in
                changed = True

    return Liveness(live_in=live_in, live_out=live_out)


def solve_instruction_liveness(cfg, liveness):
    """Retorne os conjuntos antes e depois de cada instrução."""
    instructions = cfg.function.instructions
    before = {}
    after = {}

    # Percorre cada bloco de trás para frente a partir do LIVEOUT do bloco
    for b_id, block in cfg.blocks.items():
        curr_after = set(liveness.live_out[b_id])
        for i in range(block.stop - 1, block.start - 1, -1):
            instr = instructions[i]
            after[i] = set(curr_after)
            curr_before = set(uses(instr)) | (curr_after - set(defs(instr)))
            before[i] = curr_before
            curr_after = curr_before

    return InstructionLiveness(before=before, after=after)