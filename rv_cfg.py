import ir as I
from backend_api import BasicBlock, CFG

BRANCHES = (I.Beq, I.Bne, I.Blt, I.Bge, I.Beqz, I.Bnez)


def build_cfg(function):
    instructions = function.instructions
    n = len(instructions)

    # Função vazia retorna CFG sem blocos e entrada None
    if n == 0:
        return CFG(function=function, blocks={}, entry=None)

    # Mapeia cada label para seu índice e identifica os líderes (início de cada bloco)
    label_to_idx = {}
    leaders = {0}

    for i, instr in enumerate(instructions):
        if isinstance(instr, I.LabelInstr):
            label_to_idx[instr.label] = i
            leaders.add(i)
        elif isinstance(instr, (*BRANCHES, I.Jump, I.Return)):
            if i + 1 < n:
                leaders.add(i + 1)

    # Cria os blocos básicos definindo os intervalos [start, stop)
    sorted_leaders = sorted(leaders)
    blocks = {}
    for idx, start in enumerate(sorted_leaders):
        stop = sorted_leaders[idx + 1] if idx + 1 < len(sorted_leaders) else n
        blocks[start] = BasicBlock(start=start, stop=stop)

    # Conecta os sucessores com base na última instrução de cada bloco
    for idx, start in enumerate(sorted_leaders):
        block = blocks[start]
        last_instr = instructions[block.stop - 1]
        next_block = sorted_leaders[idx + 1] if idx + 1 < len(sorted_leaders) else None

        if isinstance(last_instr, BRANCHES):
            block.successors.add(label_to_idx[last_instr.target])
            if next_block is not None:
                block.successors.add(next_block)
        elif isinstance(last_instr, I.Jump):
            block.successors.add(label_to_idx[last_instr.target])
        elif isinstance(last_instr, I.Return):
            pass
        else:
            if next_block is not None:
                block.successors.add(next_block)

    # Preenche os predecessores espelhando as arestas de sucessores
    for b_id, block in blocks.items():
        for succ_id in block.successors:
            blocks[succ_id].predecessors.add(b_id)

    return CFG(function=function, blocks=blocks, entry=0)