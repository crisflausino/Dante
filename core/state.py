from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class DanteState(BaseModel):
    """
    Estado global do sistema Dante.
    Mantém o controle do contexto da conversa, histórico e agente atual.
    """
    user_id: str = "default_user"
    messages: List[Dict[str, str]] = Field(default_factory=list)
    context: Dict[str, Any] = Field(default_factory=dict)
    current_agent: str = "orchestrator"
    executed_actions: List[str] = Field(default_factory=list)
    
    def add_message(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})

    def get_last_message(self) -> Optional[str]:
        if self.messages:
            return self.messages[-1]["content"]
        return None
