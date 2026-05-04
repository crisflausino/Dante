import streamlit as st
import requests
from datetime import datetime

st.set_page_config(page_title="Dante AI", page_icon="🧠", layout="wide", initial_sidebar_state="expanded")

API_URL = "http://localhost:8000/api/v1/chat/"

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.stApp { background: #0b0b16; color: #e2e8f0; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d0d1c 0%, #0f0f1e 100%);
    border-right: 1px solid rgba(99,102,241,0.1);
}

/* Input overrides */
[data-testid="stTextInput"] label { display: none !important; }
[data-testid="stTextInput"] input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(99,102,241,0.2) !important;
    border-radius: 12px !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.875rem !important;
    padding: 10px 14px !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: rgba(99,102,241,0.5) !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.08) !important;
    outline: none !important;
}
[data-testid="stTextInput"] input::placeholder { color: #374151 !important; }

/* Botão principal */
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important; border: none !important;
    border-radius: 12px !important; padding: 10px 20px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.875rem !important; font-weight: 500 !important;
    width: 100% !important; transition: all 0.2s ease !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 18px rgba(99,102,241,0.4) !important;
}

/* Botão limpar (sidebar) */
[data-testid="stSidebar"] .stButton > button {
    background: rgba(239,68,68,0.1) !important;
    color: #f87171 !important;
    border: 1px solid rgba(239,68,68,0.2) !important;
    box-shadow: none !important; transform: none !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(239,68,68,0.18) !important;
    transform: none !important; box-shadow: none !important;
}

/* Chat bubbles */
.bubble-user {
    background: linear-gradient(135deg, #6366f1, #7c3aed);
    color: white; padding: 11px 16px;
    border-radius: 18px 18px 4px 18px;
    font-size: 0.875rem; line-height: 1.6;
    box-shadow: 0 4px 16px rgba(99,102,241,0.3);
    max-width: 100%; word-wrap: break-word; white-space: pre-wrap;
    display: inline-block;
}
.bubble-dante {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(99,102,241,0.15);
    color: #cbd5e1; padding: 11px 16px;
    border-radius: 18px 18px 18px 4px;
    font-size: 0.875rem; line-height: 1.6;
    box-shadow: 0 2px 10px rgba(0,0,0,0.2);
    max-width: 100%; word-wrap: break-word; white-space: pre-wrap;
    display: inline-block;
}
.row-user { text-align: right; margin-bottom: 1rem; }
.row-dante { text-align: left; margin-bottom: 1rem; }
.msg-meta { font-size: 0.65rem; color: #374151; margin-top: 4px; }
.agent-tag {
    font-size: 0.62rem; color: #6366f1;
    background: rgba(99,102,241,0.1);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 6px; padding: 1px 7px; margin-left: 5px;
}

/* Status pills */
.status-online {
    display: inline-flex; align-items: center; gap: 7px;
    background: rgba(16,185,129,0.08);
    border: 1px solid rgba(16,185,129,0.22);
    border-radius: 20px; padding: 4px 12px;
    font-size: 0.72rem; color: #34d399; font-weight: 500;
}
.status-offline {
    display: inline-flex; align-items: center; gap: 7px;
    background: rgba(239,68,68,0.08);
    border: 1px solid rgba(239,68,68,0.22);
    border-radius: 20px; padding: 4px 12px;
    font-size: 0.72rem; color: #f87171; font-weight: 500;
}
.dot-on { width:7px;height:7px;border-radius:50%;background:#10b981;box-shadow:0 0 6px #10b981;animation:pulse 1.8s ease infinite; }
.dot-off { width:7px;height:7px;border-radius:50%;background:#ef4444; }

/* Section titles */
.sec-title {
    font-size: 0.63rem; font-weight: 600; color: #374151;
    text-transform: uppercase; letter-spacing: 1.2px;
    margin: 1rem 0 0.4rem;
}
.sec-item {
    font-size: 0.8rem; color: #6b7280; padding: 5px 0;
    display: flex; align-items: center; gap: 7px;
}
.sec-item-dot { width:6px;height:6px;border-radius:50%;background:#6366f1;opacity:0.55;flex-shrink:0; }

/* Welcome screen */
.welcome-wrap { text-align: center; padding: 3.5rem 0 2rem; }
.welcome-icon { font-size: 3.2rem; margin-bottom: 0.9rem; }
.welcome-title { font-size: 1.1rem; font-weight: 700; color: #818cf8; margin: 0 0 0.3rem; }
.welcome-sub { font-size: 0.82rem; color: #4b5563; margin: 0 0 1.5rem; }
.hint-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.hint-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(99,102,241,0.1);
    border-radius: 10px; padding: 10px 12px;
    font-size: 0.75rem; color: #6b7280; line-height: 1.5; text-align: left;
}
.hint-card b { color: #94a3b8; display: block; margin-bottom: 2px; }

/* Header bar */
.chat-header {
    text-align: center; padding: 1.8rem 0 0.8rem;
    border-bottom: 1px solid rgba(99,102,241,0.08);
    margin-bottom: 1.2rem;
}
.chat-title {
    font-size: 1.5rem; font-weight: 700;
    background: linear-gradient(135deg, #818cf8, #a78bfa, #c084fc);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    letter-spacing: -0.4px;
}
.chat-sub { font-size: 0.75rem; color: #374151; margin-top: 2px; }

/* Divider */
.divider { height:1px; background: linear-gradient(90deg,transparent,rgba(99,102,241,0.2),transparent); margin: 0.8rem 0; }

@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.35} }
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.25); border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

# ── Estado ────────────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

# ── Helpers ───────────────────────────────────────────────────────────────────
def api_ok() -> bool:
    try: return requests.get("http://localhost:8000/", timeout=2).status_code == 200
    except: return False

def send(text: str) -> dict:
    try:
        r = requests.post(API_URL, json={"message": text}, timeout=20)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        return {"response": "⚠️ API offline. Inicie com:\n`python -m uvicorn api.main:app --reload`", "agent_used": "error", "confidence": 0}
    except Exception as e:
        return {"response": f"⚠️ Erro: {e}", "agent_used": "error", "confidence": 0}

def now() -> str:
    return datetime.now().strftime("%H:%M")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    # Logo
    col_ic, col_tx = st.columns([1, 3])
    with col_ic:
        st.markdown('<div style="width:38px;height:38px;border-radius:10px;background:linear-gradient(135deg,#6366f1,#8b5cf6);display:flex;align-items:center;justify-content:center;font-size:1.1rem;box-shadow:0 4px 14px rgba(99,102,241,0.4);margin-top:4px">🧠</div>', unsafe_allow_html=True)
    with col_tx:
        st.markdown('<div style="font-size:0.95rem;font-weight:700;color:#e2e8f0;margin-top:6px">Dante AI</div><div style="font-size:0.68rem;color:#374151">v1.0 · MVP</div>', unsafe_allow_html=True)

    st.markdown('<div class="divider" style="margin:1rem 0"></div>', unsafe_allow_html=True)

    # Status API
    online = api_ok()
    if online:
        st.markdown('<div class="status-online"><div class="dot-on"></div>API Online</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-offline"><div class="dot-off"></div>API Offline</div>', unsafe_allow_html=True)

    # Seção: Projetos
    st.markdown("""
    <div class="sec-title">Projetos</div>
    <div class="sec-item"><div class="sec-item-dot"></div>Dante AI System</div>
    <div class="sec-item" style="opacity:0.45"><div class="sec-item-dot"></div>+ Novo projeto</div>
    """, unsafe_allow_html=True)

    # Seção: Memória
    n_msg = len(st.session_state.messages)
    st.markdown(f"""
    <div class="sec-title">Memória</div>
    <div class="sec-item"><div class="sec-item-dot"></div>Short-term: {n_msg} msg</div>
    <div class="sec-item"><div class="sec-item-dot"></div>Long-term: SQLite ativo</div>
    <div class="sec-item" style="opacity:0.45"><div class="sec-item-dot"></div>Semântica: Em breve</div>
    """, unsafe_allow_html=True)

    # Seção: Módulos
    st.markdown("""
    <div class="sec-title">Módulos</div>
    <div class="sec-item"><div class="sec-item-dot"></div>Decision Engine ✓</div>
    <div class="sec-item"><div class="sec-item-dot"></div>Context Builder ✓</div>
    <div class="sec-item"><div class="sec-item-dot"></div>Personality ✓</div>
    <div class="sec-item" style="opacity:0.45"><div class="sec-item-dot"></div>ChromaDB — em breve</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="divider" style="margin:1.2rem 0"></div>', unsafe_allow_html=True)

    if st.button("🗑️ Limpar conversa", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    if not online:
        st.markdown("""
        <div style="margin-top:10px;background:rgba(239,68,68,0.07);border:1px solid rgba(239,68,68,0.18);border-radius:10px;padding:10px 12px">
        <p style="color:#fca5a5;font-size:0.73rem;margin:0;line-height:1.7">
        <b>Para iniciar o backend:</b><br>
        <code style="font-size:0.68rem">python -m uvicorn api.main:app --reload</code>
        </p></div>
        """, unsafe_allow_html=True)

# ── Área principal ────────────────────────────────────────────────────────────
# Centralizar com colunas vazias
_, center, _ = st.columns([1, 3, 1])

with center:
    # Header
    st.markdown("""
    <div class="chat-header">
        <div class="chat-title">🧠 Dante</div>
        <div class="chat-sub">Mentor técnico · Assistente pessoal · Segundo cérebro</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Histórico de mensagens ────────────────────────────────────────────────
    if not st.session_state.messages:
        st.markdown("""
        <div class="welcome-wrap">
            <div class="welcome-icon">🧠</div>
            <div class="welcome-title">Olá, eu sou o Dante.</div>
            <div class="welcome-sub">Mentor técnico e seu segundo cérebro. Por onde começamos?</div>
            <div class="hint-grid">
                <div class="hint-card"><b>💡 Ideias</b>Criar nota sobre nova ideia de projeto</div>
                <div class="hint-card"><b>🐛 Debug</b>Meu código Python está com erro de import</div>
                <div class="hint-card"><b>🏗️ Arquitetura</b>Como estruturar uma API RESTful?</div>
                <div class="hint-card"><b>📋 Planejamento</b>Monta um roadmap de features pra mim</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for msg in st.session_state.messages:
            role = msg["role"]
            content = msg["content"].replace("<", "&lt;").replace(">", "&gt;")
            time_str = msg.get("time", "")
            agent = msg.get("agent", "")

            if role == "user":
                st.markdown(f"""
                <div class="row-user">
                    <div class="bubble-user">{content}</div>
                    <div class="msg-meta">{time_str}</div>
                </div>""", unsafe_allow_html=True)
            else:
                badge = f'<span class="agent-tag">{agent}</span>' if agent and agent != "error" else ""
                st.markdown(f"""
                <div class="row-dante">
                    <div class="bubble-dante">{content}</div>
                    <div class="msg-meta">{time_str}{badge}</div>
                </div>""", unsafe_allow_html=True)

    # ── Input bar ─────────────────────────────────────────────────────────────
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    col_txt, col_btn = st.columns([5, 1])

    with col_txt:
        user_input = st.text_input(
            "msg", placeholder="Digite sua mensagem para o Dante...",
            label_visibility="collapsed", key="chat_input"
        )
    with col_btn:
        clicked = st.button("Enviar ➤", use_container_width=True)

# ── Envio ─────────────────────────────────────────────────────────────────────
if (clicked or user_input) and user_input.strip():
    st.session_state.messages.append({"role": "user", "content": user_input.strip(), "time": now()})

    with st.spinner("Dante está pensando..."):
        result = send(user_input.strip())

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["response"],
        "time": now(),
        "agent": result.get("agent_used", "mentor_agent"),
        "confidence": result.get("confidence", 1.0)
    })
    st.rerun()
