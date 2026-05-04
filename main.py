import os
import re
from flask import Flask, request, Response
from twilio.twiml.voice_response import VoiceResponse, Gather
from telegram_bot import send_reservation_notification
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Armazena dados temporários da chamada em memória (por CallSid)
call_data = {}

def twiml_response(twiml):
    return Response(str(twiml), mimetype="application/xml")


@app.route("/voice/incoming", methods=["POST"])
def incoming_call():
    """Chamada recebida — apresenta o atendedor automático."""
    call_sid = request.form.get("CallSid")
    caller = request.form.get("From", "Desconhecido")

    call_data[call_sid] = {"telefone": caller}

    response = VoiceResponse()
    gather = Gather(
        input="speech",
        action="/voice/nome",
        method="POST",
        language="pt-PT",
        speech_timeout="auto",
        timeout=5
    )
    gather.say(
        "Olá! Obrigado por contactar o Restaurante O Casalinho. "
        "De momento não conseguimos atender a sua chamada. "
        "Por favor, diga o seu nome para fazermos a sua reserva.",
        language="pt-PT",
        voice="Polly.Ines"
    )
    response.append(gather)
    response.redirect("/voice/timeout")
    return twiml_response(response)


@app.route("/voice/nome", methods=["POST"])
def get_nome():
    """Recebe o nome e pergunta o nº de pessoas."""
    call_sid = request.form.get("CallSid")
    nome = request.form.get("SpeechResult", "").strip()

    if call_sid in call_data:
        call_data[call_sid]["nome"] = nome if nome else "Não indicado"

    response = VoiceResponse()
    gather = Gather(
        input="speech",
        action="/voice/pessoas",
        method="POST",
        language="pt-PT",
        speech_timeout="auto",
        timeout=5
    )
    gather.say(
        f"Obrigado, {nome}. Para quantas pessoas é a reserva?",
        language="pt-PT",
        voice="Polly.Ines"
    )
    response.append(gather)
    response.redirect("/voice/timeout")
    return twiml_response(response)


@app.route("/voice/pessoas", methods=["POST"])
def get_pessoas():
    """Recebe nº de pessoas e pergunta data e hora."""
    call_sid = request.form.get("CallSid")
    pessoas = request.form.get("SpeechResult", "").strip()

    if call_sid in call_data:
        call_data[call_sid]["pessoas"] = pessoas if pessoas else "Não indicado"

    response = VoiceResponse()
    gather = Gather(
        input="speech",
        action="/voice/data",
        method="POST",
        language="pt-PT",
        speech_timeout="auto",
        timeout=8
    )
    gather.say(
        "Para que data e hora pretende a reserva? "
        "Por favor diga o dia, o mês e a hora.",
        language="pt-PT",
        voice="Polly.Ines"
    )
    response.append(gather)
    response.redirect("/voice/timeout")
    return twiml_response(response)


@app.route("/voice/data", methods=["POST"])
def get_data():
    """Recebe data/hora, confirma e envia para Telegram."""
    call_sid = request.form.get("CallSid")
    data_hora = request.form.get("SpeechResult", "").strip()

    if call_sid in call_data:
        call_data[call_sid]["data_hora"] = data_hora if data_hora else "Não indicado"

    dados = call_data.get(call_sid, {})

    # Envia notificação para o Telegram
    try:
        send_reservation_notification(dados)
    except Exception as e:
        print(f"Erro ao enviar Telegram: {e}")

    response = VoiceResponse()
    response.say(
        "Perfeito! Recebemos o seu pedido de reserva. "
        "Entraremos em contacto em breve para confirmar a disponibilidade. "
        "Obrigado e até breve!",
        language="pt-PT",
        voice="Polly.Ines"
    )
    response.hangup()

    # Limpa dados da chamada
    call_data.pop(call_sid, None)

    return twiml_response(response)


@app.route("/voice/timeout", methods=["POST"])
def timeout():
    """Se o utilizador não responder."""
    call_sid = request.form.get("CallSid")
    call_data.pop(call_sid, None)

    response = VoiceResponse()
    response.say(
        "Não conseguimos ouvir a sua resposta. Por favor tente ligar novamente. Obrigado.",
        language="pt-PT",
        voice="Polly.Ines"
    )
    response.hangup()
    return twiml_response(response)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
