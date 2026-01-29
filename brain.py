import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3
from datetime import datetime, timedelta

app = FastAPI()

# --- CONFIGURAÇÕES ---
DB_SESSION = "sessions.db"
TIMEOUT_MINUTOS = 30

# Marca invisível para identificar mensagens enviadas pelo robô
MARCA_ROBO = "\u200B"

class WhatsappMessage(BaseModel):
    sender: str
    text: str
    name: str
    is_support: bool = False

# --- FUNÇÕES DE BASE DE DADOS ---
def execute_db(query, params=()):
    with sqlite3.connect(DB_SESSION) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor

def init_db():
    execute_db("""
        CREATE TABLE IF NOT EXISTS sessions (
            sender TEXT PRIMARY KEY,
            mode TEXT DEFAULT 'BOT',
            updated_at DATETIME
        )
    """)

init_db()

def get_chat_state(sender):
    cursor = execute_db("SELECT mode, updated_at FROM sessions WHERE sender = ?", (sender,))
    result = cursor.fetchone()
    if result:
        return result[0], datetime.fromisoformat(result[1])
    return 'BOT', datetime.now()

def update_session(sender, mode):
    execute_db("""
        INSERT INTO sessions (sender, mode, updated_at) 
        VALUES (?, ?, ?) 
        ON CONFLICT(sender) DO UPDATE SET mode=excluded.mode, updated_at=excluded.updated_at
    """, (sender, mode, datetime.now()))

# --- CÉREBRO (LÓGICA) ---
@app.post("/webhook")
def process_message(msg: WhatsappMessage):
    texto_usuario = msg.text.lower().strip()
    sender = msg.sender

    # 1. INTERVENÇÃO DO SUPORTE (Encerramento Manual)
    if msg.is_support:
        comandos_encerrar = ["atendimento finalizado", "encerrar", "#voltar", "Disponha!", "disponha!"]

        if texto_usuario in comandos_encerrar or texto_usuario.startswith("#"):
            update_session(sender, 'BOT')
            print(f"[SUPORTE] Atendimento encerrado para {sender}.")
            return {"reply": "✅ *Atendimento Finalizado pelo Suporte.*\n\n🤖 O assistente virtual foi reativado."}
        
        else: 
            update_session(sender, 'HUMAN')
            print(f"[SUPORTE] Intervenção manual. Modo HUMAN ativado para {sender}.")
            return {"reply": ""}
    
    # 2. VERIFICAÇÃO DE ESTADO E TIMEOUT
    current_mode, last_update = get_chat_state(sender)
    
    if current_mode == 'HUMAN' and (datetime.now() - last_update > timedelta(minutes=TIMEOUT_MINUTOS)):
        print(f"[TIMEOUT] {msg.name} resetado para BOT por inatividade.")
        current_mode = 'BOT'

    update_session(sender, current_mode) 

    # 3. MODO HUMANO (Silêncio ou Encerramento pelo Cliente)
    if current_mode == 'HUMAN':
        frases_fim = ["atendimento finalizado", "encerrar", "#voltar", "obrigado tchau"]
        
        if any(f in texto_usuario for f in frases_fim):
            update_session(sender, 'BOT')
            return {"reply": "✅ *Atendimento Encerrado.*\n\n🤖 O assistente virtual foi reativado."}
        
        return {"reply": ""}

    # --- MENU DO ROBÔ ---
    resposta = ""
    
    if texto_usuario == "1":
        resposta = "🔐 Se a internet estiver lenta, tente reiniciar seu computador.\nE verifique em qual rede você está conectado."
        
    elif texto_usuario == "2":
        resposta = "🖨️ Verifique se há papel na bandeja e se há tinta. Tente desligar e ligar a impressora."
        
    elif texto_usuario == "3":
        resposta = "Vou verificar os servidores... 🕵️\n(Simulação: Servidores Online).\n\nTente reiniciar seu navegador ou, se precisar, abra um chamado no GLPI."
    
    elif texto_usuario == "4":
        update_session(sender, 'HUMAN')
        print('\a') 
        
        resposta = (
            "Ok! Já notifiquei o Suporte. Aguarde que em breve um atentende deve te chamar.\n\n"
            "*O atendimento será encerrado automaticamente após inatividade de 30 minutos.*"
        )

    elif texto_usuario == "5":
        resposta = ("🔗 *Aqui estão os links dos sistemas:*\n\n"
        "GLPI Interno: https://192.168.1.124:4443/\n"
        "GLPI Externo: https://45.235.44.128:4443/\n"
        "Servidor Interno: 192.168.1.254\n"
        "Servidor Externo: 45.235.44.128:45397\n\n"
        "*Lembrando que os servidores não acessam pelo navegador e sim pelo acesso remoto.*"
        )

    else:
        # SE NÃO FOR NÚMERO, É o MENU!""
        resposta = (
            f"Olá {msg.name}, sou o Assistente da TI! 🤖\n"
            "Como posso ajudar?\n\n"
            "1. *Wifi* - Internet lenta\n"
            "2. *Impressora* - Não imprime\n"
            "3. *Sistema* - Erros\n"
            "4. *Falar com suporte* - Chamar um atendente\n"
            "5. *Links* - Acesso aos links dos sistemas\n\n"
            "Digite o número da opção desejada:"
        )

    if resposta:
        return {"reply": resposta + MARCA_ROBO}
    
    return {"reply": resposta}

if __name__ == "__main__":
    # Garante que roda acessível na rede e na porta certa
    uvicorn.run("brain:app", host="0.0.0.0", port=5000, reload=False)