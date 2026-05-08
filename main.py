import os
import json
import logging
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv
import requests
from chatbot import process_message

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

app = Flask(__name__, static_folder='.')
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Twilio config
TWILIO_SID = os.getenv('TWILIO_SID')
TWILIO_TOKEN = os.getenv('TWILIO_TOKEN')
TWILIO_WHATSAPP = os.getenv('TWILIO_WHATSAPP')

# Meta config
META_PHONE_NUMBER_ID = os.getenv('META_PHONE_NUMBER_ID')
META_ACCESS_TOKEN = os.getenv('META_ACCESS_TOKEN')
VERIFY_TOKEN = os.getenv('VERIFY_TOKEN', 'mi_token_seguro_123')


def send_whatsapp_message(phone, message):
    """Send message via Meta WhatsApp API"""
    if not META_PHONE_NUMBER_ID or not META_ACCESS_TOKEN:
        logger.error("Meta credentials not configured")
        return False
    
    # Clean phone number
    phone = phone.replace('+', '').replace('-', '').replace(' ', '')
    
    url = f"https://graph.facebook.com/v21.0/{META_PHONE_NUMBER_ID}/messages"
    
    headers = {
        "Authorization": f"Bearer {META_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "text",
        "text": {"body": message}
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        if response.status_code in [200, 201]:
            logger.info(f"Message sent to {phone}")
            return True
        else:
            logger.error(f"Meta API error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        return False


@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    """Meta webhook for WhatsApp incoming messages"""
    if request.method == 'GET':
        token = request.args.get('hub.verify_token')
        mode = request.args.get('hub.mode')
        challenge = request.args.get('hub.challenge')
        
        if token == VERIFY_TOKEN and mode == 'subscribe':
            logger.info("Webhook verified")
            return jsonify({"status": "ok"}), 200
        else:
            logger.error("Webhook verification failed")
            return jsonify({"error": "Verification failed"}), 403
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            logger.info(f"Received webhook: {json.dumps(data)}")
            
            if data.get('object') == 'whatsapp_business_account':
                entries = data.get('entry', [])
                for entry in entries:
                    for change in entry.get('changes', []):
                        value = change.get('value', {})
                        messages = value.get('messages', [])
                        
                        for msg in messages:
                            phone = msg.get('from')
                            text = msg.get('text', {}).get('body', '')
                            
                            if phone and text:
                                logger.info(f"Message from {phone}: {text}")
                                
                                respuesta = process_message(text)
                                send_whatsapp_message(phone, respuesta)
            
            return jsonify({"status": "ok"}), 200
        
        except Exception as e:
            logger.error(f"Error processing webhook: {e}")
            return jsonify({"error": str(e)}), 500


@app.route('/test', methods=['GET'])
def test():
    phone = request.args.get('phone', '1234567890')
    text = request.args.get('text', 'Hola')
    
    respuesta = process_message(text)
    
    return jsonify({
        "input": text,
        "response": respuesta,
        "phone": phone
    })


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"}), 200


@app.route('/')
def index():
    return send_from_directory('.', 'index.html')


@app.route('/chat')
def chat():
    text = request.args.get('text', '')
    first = request.args.get('first', 'false').lower() == 'true'
    respuesta = process_message(text, first)
    return jsonify({"response": respuesta})


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)