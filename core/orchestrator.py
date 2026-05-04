from core.state import DanteState
from memory.memory_manager import MemoryManager
from tools.obsidian_tools import ObsidianIntegration
from agents.mentor_agent import MentorAgent
from core.decision_engine import DecisionEngine
from core.context_builder import ContextBuilder

class Orchestrator:
    """
    Orquestrador Local: Coordena a IA Local (Ollama) e o Segundo Cérebro (Obsidian).
    """
    def __init__(self):
        self.state = DanteState()
        self.memory = MemoryManager()
        self.obsidian = ObsidianIntegration() # Vault local
        self.mentor = MentorAgent()           # Ollama local
        self.decision_engine = DecisionEngine()
        self.context_builder = ContextBuilder()

    def handle_user_input(self, text: str) -> str:
        """Processa a entrada do usuário e orquestra a resposta local."""
        self.state.add_message("user", text)
        self.memory.add_interaction("user", text)
        
        # 1. Construir Contexto
        context = self.context_builder.build(text, self.memory)
        
        # 2. Decidir Rota
        decision = self.decision_engine.decide(text, context["recent_messages"])
        self.state.context["last_decision"] = decision
        
        # 3. Executar
        response = self._execute_decision(decision, context)
        
        self.state.add_message("assistant", response)
        self.memory.add_interaction("assistant", response)
        
        return response

    def _execute_decision(self, decision: dict, context: dict) -> str:
        action_type = decision.get("type")
        action_name = decision.get("name")
        user_input = decision.get("parameters", {}).get("input", "")

        if action_type == "tool":
            if action_name == "create_note":
                # Tenta extrair um título simples
                title = user_input.split("sobre")[-1].strip() if "sobre" in user_input else "Nota Automática"
                content = f"Memória capturada: {user_input}"
                return self.obsidian.create_note(title[:30], content)
                
            elif action_name == "read_note":
                notes = self.obsidian.list_notes()
                return f"Notas encontradas no Obsidian: {', '.join(notes)}" if notes else "Nenhuma nota encontrada."
                
        elif action_type == "agent":
            if action_name == "mentor_agent":
                return self.mentor.process(user_input, context)

        return "Desculpe, não consegui processar sua solicitação localmente."
