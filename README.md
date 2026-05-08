# Chatbot WhatsApp con Gemini AI

Bot de WhatsApp que responde preguntas sobre trámites municipales usando un Excel como base de conocimiento y Google Gemini AI para generar respuestas naturais.

## Estructura

```
bot/
├── main.py              # Servidor Flask
├── chatbot.py           # Lógica del chatbot
├── .env                # Credenciales (NO compartir)
├── requirements.txt   # Dependencias
└── FORMATO MAPEO TRÁMITES.xlsx  # Base de datos
```

## 安装

```bash
pip install -r requirements.txt
```

## Configuración

Edita el archivo `.env` con tus credenciales:

```env
# WhatsApp API Meta (obtenido de Meta for Developers)
META_PHONE_NUMBER_ID=tu_phone_number_id
META_ACCESS_TOKEN=tu_access_token

# Google Gemini AI (obtenido de Google AI Studio)
GEMINI_API_KEY=tu_api_key

# Token de verificación para webhook (cámbialo)
VERIFY_TOKEN=tu_verify_token
```

## Ejecución

```bash
python main.py
```

El servidor corre en `http://localhost:5000`

## WhatsApp Webhook

Configura en Meta for Developers:
- **URL de Webhook**: `https://tu-dominio.com/webhook`
- **Token de verificación**: El que definiste en `.env`

## Pruebas

```bash
# Prueba sin WhatsApp
curl "http://localhost:5000/test?text=licencia%20de%20funcionamiento"
```

## Notas

- El Excel se carga una vez al iniciar (209 trámites disponibles)
- Si no hay API Key de Gemini, responde con formato básico
- Con Gemini las respuestas son más naturales y educadas