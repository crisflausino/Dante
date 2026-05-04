import os
import requests
import json

class MentorAgent:
    """
    Mentor Agent Local: Usa o Ollama para processamento 100% local.
    """
    def __init__(self):
        # URL padrão do Ollama
        self.base_url = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
        self.model = os.getenv("OLLAMA_MODEL", "llama3") # ou mistral
        self.prompt_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prompts", "system_prompt.txt")

    def _get_system_prompt(self) -> str:
        try:
            with open(self.prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            return "Você é o Dante, um mentor técnico estratégico e assistente pessoal."

    def process(self, prompt: str, context: dict = None) -> str:
        """Envia o prompt para o Ollama local."""
        system_prompt = self._get_system_prompt()
        
        # Constrói o prompt completo (Ollama /api/generate usa um único campo prompt)
        full_context = ""
        if context:
            recent = context.get("recent_messages", [])
            for msg in recent:
                full_context += f"{msg['role'].upper()}: {msg['content']}\n"
        
        full_prompt = f"SYSTEM: {system_prompt}\n{full_context}USER: {prompt}\nASSISTANT:"

        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_predict": 500
            }
        }

        try:
            response = requests.post(self.base_url, json=payload, timeout=60)
            response.raise_for_status()
            return response.json().get("response", "Erro: Resposta vazia do Ollama.")
        except Exception as e:
            return f"⚠️ Erro ao contatar Ollama Local: {str(e)}. Certifique-se de que o Ollama está rodando e o modelo '{self.model}' foi baixado (`ollama run {self.model}`)."
