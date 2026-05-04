# 📞 Casalinho Bot — Atendedor Automático de Reservas

Sistema automático que atende chamadas não respondidas, recolhe dados de reserva por voz e notifica o responsável via Telegram.

## Fluxo

```
Chamada entra → Twilio interceta → Voz recolhe dados → Flask processa → Telegram notifica
```

## Setup

### 1. Telegram Bot

1. Fala com [@BotFather](https://t.me/BotFather) no Telegram
2. `/newbot` → dá um nome → copia o **token**
3. Para obter o teu **Chat ID**:
   - Envia uma mensagem ao bot
   - Abre: `https://api.telegram.org/bot<TOKEN>/getUpdates`
   - Copia o valor de `"id"` dentro de `"chat"`

### 2. Twilio

1. Vai à [Twilio Console](https://console.twilio.com)
2. Copia **Account SID** e **Auth Token**
3. Compra (ou usa número trial) um número de telefone
4. Em **Phone Numbers → Manage → Active Numbers → o teu número**:
   - Em "A call comes in" → Webhook → `https://SEU-DOMINIO.railway.app/voice/incoming`
   - Método: `HTTP POST`

### 3. Railway

1. Cria repositório GitHub com este código
2. Liga ao Railway → New Project → Deploy from GitHub
3. Em **Variables**, adiciona:

```
TWILIO_ACCOUNT_SID=...
TWILIO_AUTH_TOKEN=...
TELEGRAM_TOKEN=...
TELEGRAM_CHAT_ID=...
```

4. Copia o domínio gerado pelo Railway e mete no Twilio (passo 2.4)

### 4. Ficheiro .env (local)

```bash
cp .env.example .env
# edita com os teus valores
```

## Teste

Liga para o número Twilio — o bot atende, faz as perguntas, e deves receber no Telegram:

```
🍽️ Nova Reserva — O Casalinho
━━━━━━━━━━━━━━━━━━
👤 Nome: João Silva
👥 Pessoas: 4
📅 Data/Hora: sábado dia 10 às 20 horas
📞 Telefone: +351912345678
━━━━━━━━━━━━━━━━━━
⚠️ Reserva pendente de confirmação
```
