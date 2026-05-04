import re

class DecisionEngine:
    """
    Motor de Decisão Local: Identifica intenções do usuário para rotear entre 
    agentes técnicos ou ferramentas de memória (Obsidian).
    """
    def __init__(self):
        # Gatilhos simples para ferramentas (Heurística)
        self.tool_triggers = {
            "create_note": [r"anote", r"salve", r"crie uma nota", r"lembre-se", r"guarde isso"],
            "read_note": [r"leia", r"busque na memória", r"o que você sabe sobre", r"mostre a nota"]
        }

    def decide(self, user_input: str, history: list = None) -> dict:
        """
        Decide a próxima ação. 
        Retorna um dicionário estruturado com o tipo de ação e confiança.
        """
        user_input_lower = user_input.lower()

        # 1. Checa Heurísticas (Ferramentas do Obsidian)
        for action, patterns in self.tool_triggers.items():
            for pattern in patterns:
                if re.search(pattern, user_input_lower):
                    return {
                        "type": "tool",
                        "name": action,
                        "confidence": 0.95,
                        "parameters": {"input": user_input}
                    }

        # 2. Rota Padrão: Mentor Agent (Processamento de Linguagem)
        return {
            "type": "agent",
            "name": "mentor_agent",
            "confidence": 1.0,
            "parameters": {"input": user_input}
        }
