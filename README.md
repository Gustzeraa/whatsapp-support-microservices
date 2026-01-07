# 🤖 Bot de Suporte TI (Node.js + Python)

Sistema de atendimento automático para WhatsApp. Utiliza **Node.js** para conectar ao WhatsApp (via WPPConnect) e **Python** para processar a lógica de atendimento e banco de dados.

## 📋 Funcionalidades

- **Menu Automático:** Responde dúvidas frequentes (Wi-Fi, Impressora, Links).
- **Transbordo Humano:** Ao escolher a opção "Falar com Humano", o robô fica mudo e notifica o suporte.
- **Encerramento Remoto:** O atendente digita *"Atendimento finalizado"* no chat para encerrar o chamado e reativar o robô.
- **Timeout:** Se o cliente não responder por 30 minutos durante o atendimento humano, o robô assume o controle novamente.

## 🛠️ Pré-requisitos

Certifique-se de ter instalado:
- Node.js (v18+)
- Python (v3.10+)
- PM2 (Gerenciador de Processos):
  ```bash
  npm install pm2 -g
