const wppconnect = require('@wppconnect-team/wppconnect');
const axios = require('axios');

// Endereço do seu Cérebro em Python
const PYTHON_API_URL = 'http://127.0.0.1:5000/webhook';

wppconnect
  .create({
    session: 'suporte-ti',
    headless: true, 
    logQR: true, 
    // Opção extra para garantir que ele injete os scripts necessários
    disableWelcome: true, 
  })
  .then((client) => start(client))
  .catch((error) => console.log(error));

function start(client) {
  console.log('✅ Bot do WhatsApp Iniciado!');

  client.onAnyMessage(async (message) => {
    
    // Filtros Iniciais (Status, Grupo, Tipos).
    if (message.isStatus || message.from === 'status@broadcast') return;
    const tipoAceitos = ['chat', 'image', 'video', 'audio', 'document', 'ptt', 'sticker', 'location', 'vcard'];
    if (message.isGroupMsg || !tipoAceitos.includes(message.type)) return;

    if (message.body && message.body.includes('\u200B')) {
      // Ignora mensagens com a marca de robô (inserida pelo Python)
      return;
    }

    let numeroCliente = message.from;
    let ehSuporte = false;

    // Tratamento de corpo da mensagem
    let corpoMensagem = message.body || "";
    if (message.type === 'imagem' || message.type === 'video' || message.type === 'audio' || message.type === 'document') {
        corpoMensagem = message.caption || "[MIDIA]";
    }

    // 2. LÓGICA DO ATENDENTE (VOCÊ)
    if (message.fromMe) {
        numeroCliente = message.to;
        ehSuporte = true;

        console.log(`👮‍♂️ [SUPORTE] Enviando comando de encerrar para: ${numeroCliente}`);
    }

    // Se chegou até aqui, ou é msg do cliente ou é comando do suporte
    try {
      const respostaDoCerebro = await axios.post(PYTHON_API_URL, {
        sender: numeroCliente,
        text: corpoMensagem, // Garante que não vá nulo
        name: message.sender.pushname || "Usuario",
        is_support: ehSuporte 
      });

      // 4. Se o Python responder algo (msg de despedida), o Bot envia para o CLIENTE
      if (respostaDoCerebro.data && respostaDoCerebro.data.reply) {
        // Pequeno delay para parecer natural e evitar bloqueio
        await new Promise(r => setTimeout(r, 1000));
        await client.sendText(numeroCliente, respostaDoCerebro.data.reply);
      }

    } catch (error) {
      // Ignora erros de conexão recusada (quando o python reinicia) para não sujar o log
      if (!error.message.includes('ECONNREFUSED')) {
        console.error('❌ Erro:', error.message);
      }
    }
  });
}