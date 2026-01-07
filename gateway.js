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

  // MUDANÇA 1: Usar onAnyMessage em vez de onMessage
  client.onAnyMessage(async (message) => {
    
    // Filtro de segurança básico (ignora status, atualizações de grupo, etc)
    if (message.isGroupMsg || message.type !== 'chat') return;

    let numeroCliente = message.from;
    let ehSuporte = false;

    // 2. LÓGICA DO ATENDENTE (VOCÊ)
    if (message.fromMe) {
        // Se a mensagem saiu de MIM, o cliente é o destino (to)
        numeroCliente = message.to; 
        ehSuporte = true;

        // Limpeza do texto para garantir que pegamos o comando
        const texto = (message.body || "").toLowerCase();
        
        // Verifica se tem as palavras chaves
        if (!texto.includes("finalizado") && !texto.includes("encerrar")) {
            return; // Se não for comando, ignora
        }
        console.log(`👮‍♂️ [SUPORTE] Enviando comando de encerrar para: ${numeroCliente}`);
    } 
    // Se for mensagem do cliente (não sou eu)
    else {
        // Log para ver se está chegando
        // console.log(`📩 Cliente: ${message.body}`);
    }

    // Se chegou até aqui, ou é msg do cliente ou é comando do suporte
    try {
      const respostaDoCerebro = await axios.post(PYTHON_API_URL, {
        sender: numeroCliente,
        text: message.body || "", // Garante que não vá nulo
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