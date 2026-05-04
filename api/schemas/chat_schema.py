from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    """Schema de entrada para o endpoint /chat."""
    message: str = Field(..., min_length=1, description="Mensagem do usuário para o Dante")
    user_id: str = Field(default="default_user", description="ID do usuário (para sessões futuras)")

class ChatResponse(BaseModel):
    """Schema de saída padronizado do endpoint /chat."""
    response: str = Field(..., description="Resposta gerada pelo Dante")
    agent_used: str = Field(default="mentor_agent", description="Agente que processou a requisição")
    confidence: float = Field(default=1.0, description="Nível de confiança da decisão tomada")
