import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Any

class MemoryManager:
    """
    Gerenciador de Memória para o Dante.
    Implementa memória de longo prazo usando SQLite.
    (Em uma versão completa, usaria ChromaDB para semântica)
    """
    def __init__(self, db_path: str = "dante_memory.db"):
        self.db_path = db_path
        self._init_db()
        self.short_term: List[Dict[str, str]] = []

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                role TEXT,
                content TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT,
                information TEXT,
                timestamp TEXT
            )
        ''')
        conn.commit()
        conn.close()

    def add_interaction(self, role: str, content: str):
        # Short-term
        self.short_term.append({"role": role, "content": content})
        # Keep short term bounded
        if len(self.short_term) > 20:
            self.short_term.pop(0)

        # Long-term (SQLite)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO conversation_history (timestamp, role, content) VALUES (?, ?, ?)",
            (datetime.now().isoformat(), role, content)
        )
        conn.commit()
        conn.close()

    def save_knowledge(self, topic: str, information: str):
        """Salva conhecimento importante sobre o usuário ou projeto"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO user_knowledge (topic, information, timestamp) VALUES (?, ?, ?)",
            (topic, information, datetime.now().isoformat())
        )
        conn.commit()
        conn.close()

    def get_recent_history(self, limit: int = 5) -> List[Dict[str, str]]:
        return self.short_term[-limit:]
    
    def get_knowledge_by_topic(self, topic: str) -> List[str]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT information FROM user_knowledge WHERE topic LIKE ? ORDER BY id DESC",
            (f"%{topic}%",)
        )
        results = [row[0] for row in cursor.fetchall()]
        conn.close()
        return results
