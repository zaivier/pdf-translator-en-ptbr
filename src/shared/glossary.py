GLOSSARY: dict[str, str] = {
    "Mutual Exclusion": "Exclusão Mútua",
    "Deadlock": "Impasse (Deadlock)",
    "Liveness": "Vivacidade (Liveness)",
    "Race Conditions": "Condições de Corrida",
    "Atomic Operations": "Operações Atômicas",
    "Thread": "Thread",
    "Process": "Processo",
    "Semaphore": "Semáforo",
    "Monitor": "Monitor",
    "Critical Section": "Seção Crítica",
    "Concurrency": "Concorrência",
    "Parallelism": "Paralelismo",
    "Distributed System": "Sistema Distribuído",
    "Consensus": "Consenso",
    "Fault Tolerance": "Tolerância a Falhas",
}


def format_glossary() -> str:
    """Formata o glossário para inclusão no prompt."""
    lines = [f"- {en} → {pt}" for en, pt in GLOSSARY.items()]
    return "\n".join(lines)
