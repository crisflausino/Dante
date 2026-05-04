import json
from typing import Dict, Any, List

class ContextBuilder:
    """
    Constrói e filtra o contexto que será enviado para a IA.
    Implementa Controle de Contexto (Context Budget) para não ultrapassar tokens
    priorizando as informações mais vitais.
    """
    def __init__(self):
        self.base_profile = {
            "name": "Usuário Principal",
            "preferences": "Respostas diretas, foco em código modular e clean architecture."
        }
        # Controle de Budget de Tokens
        self.MAX_TOKENS = 1000 # Limite aproximado do payload
        self.CHARS_PER_TOKEN = 4 # Estimativa heurística (1 token ~= 4 chars)

    def _estimate_tokens(self, text: str) -> int:
        return len(text) // self.CHARS_PER_TOKEN

    def build(self, user_input: str, memory_manager: Any) -> Dict[str, Any]:
        """
        Monta o pacote de contexto otimizado com base em um budget de tokens.
        Prioridade: 1. Mensagens Recentes -> 2. Memórias Relevantes -> 3. Perfil
        (Ajustado à prioridade solicitada).
        """
        budget = self.MAX_TOKENS
        
        # 1. Histórico Recente (Prioridade 1)
        raw_recent = memory_manager.get_recent_history(limit=5)
        approved_recent = []
        for msg in reversed(raw_recent): # Avalia da mais recente para a mais antiga
            msg_str = msg.get("content", "")
            tokens = self._estimate_tokens(msg_str)
            if budget - tokens > 0:
                approved_recent.insert(0, msg) # Mantém ordem cronológica
                budget -= tokens
            else:
                break # Estourou o budget
                
        # 2. Memórias Relevantes (Prioridade 2)
        raw_memories = self._extract_relevant_memories(user_input, memory_manager)
        approved_memories = []
        for mem in raw_memories:
            tokens = self._estimate_tokens(mem)
            if budget - tokens > 0:
                approved_memories.append(mem)
                budget -= tokens
            else:
                break # Estourou o budget
                
        # 3. Perfil de Usuário (Prioridade 3)
        profile_str = json.dumps(self.base_profile)
        profile_tokens = self._estimate_tokens(profile_str)
        
        # Se não sobrar budget para o perfil completo, enviamos um simplificado ou vazio
        final_profile = self.base_profile if budget - profile_tokens > 0 else {"name": "Usuário Principal"}
        
        return {
            "recent_messages": approved_recent,
            "relevant_memories": approved_memories,
            "user_profile": final_profile,
            "budget_remaining": budget
        }

    def _extract_relevant_memories(self, user_input: str, memory_manager: Any) -> List[str]:
        """Heurística simples para busca de longo prazo."""
        keywords = [word.lower() for word in user_input.split() if len(word) > 3]
        memories = []
        for kw in keywords:
            results = memory_manager.get_knowledge_by_topic(kw)
            memories.extend(results)
        unique_memories = list(dict.fromkeys(memories))
        return unique_memories[:5] # Retorna mais itens, o budget cortará o excesso
