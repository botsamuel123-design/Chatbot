import os
import pandas as pd
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

EXCEL_PATH = os.getenv('EXCEL_PATH', 'BASE CHATBOT.xlsx')

INTRO_FILE = os.path.join(os.path.dirname(__file__), 'intro.txt')
if os.path.exists(INTRO_FILE):
    with open(INTRO_FILE, 'r', encoding='utf-8') as f:
        INTRO_MESSAGE = f.read().strip()
else:
    INTRO_MESSAGE = "Hola! Soy el bot de informacion de tramites. En que puedo ayudarte?"


class Chatbot:
    def __init__(self):
        self.tramites = []
        self.last_results = []
        self.last_tramite_name = None
        self._load_excel()

    def _load_excel(self):
        df = pd.read_excel(EXCEL_PATH, sheet_name='Hoja1', header=None)
        headers = df.iloc[7].tolist()
        df = df.iloc[8:].reset_index(drop=True)
        df.columns = headers
        
        for _, row in df.iterrows():
            nombre = row.get('NOMBRE DEL TRÁMITE', '')
            if pd.notna(nombre):
                self.tramites.append({
                    'nombre': str(nombre).strip(),
                    'municipio': str(row.get('MUNICIPIO', '')).strip() if pd.notna(row.get('MUNICIPIO')) else '',
                    'area': str(row.get('ÁREA / DIRECCIÓN / JEFATURA', '')).strip() if pd.notna(row.get('ÁREA / DIRECCIÓN / JEFATURA')) else '',
                    'requisitos': str(row.get('REQUISITOS DEL TRÁMITE', '')).strip() if pd.notna(row.get('REQUISITOS DEL TRÁMITE')) else '',
                    'costo': str(row.get('COSTO DEL TRÁMITE', '')).strip() if pd.notna(row.get('COSTO DEL TRÁMITE')) else '',
                    'tiempo': str(row.get('TIEMPO DE RESPUESTA', '')).strip() if pd.notna(row.get('TIEMPO DE RESPUESTA')) else '',
                    'modalidad': str(row.get('MODALIDAD (PRESENCIAL/LÍNEA/AMBOS)', '')).strip() if pd.notna(row.get('MODALIDAD (PRESENCIAL/LÍNEA/AMBOS)')) else '',
                    'vigencia': str(row.get('VIGENCIA DEL TRÁMITE', '')).strip() if pd.notna(row.get('VIGENCIA DEL TRÁMITE')) else '',
                    'informacion': str(row.get('INFORMACIÓN DEL TRÁMITE', '')).strip() if pd.notna(row.get('INFORMACIÓN DEL TRÁMITE')) else '',
                })
        
        print(f"Loaded {len(self.tramites)} tramites")

    def search(self, query):
        query_lower = query.lower()
        query_words = query_lower.split()
        query_words = [w for w in query_words if len(w) > 2]
        
        results = []
        
        for t in self.tramites:
            score = 0
            nombre_lower = t['nombre'].lower()
            exact_match = query_lower in nombre_lower
            
            for word in query_words:
                if word in nombre_lower:
                    score += 50
            
            if exact_match:
                score = 1000
            
            if score > 0:
                results.append((t, score))
        
        results.sort(key=lambda x: x[1], reverse=True)
        
        if results and results[0][1] >= 500:
            return [results[0][0]]
        
        return [r[0] for r in results[:10]]

    def get_tramite_by_name(self, name):
        name_lower = name.lower()
        for t in self.tramites:
            if name_lower in t['nombre'].lower():
                return t
        return None

    def search_horario(self, query):
        query_lower = query.lower()
        
        # Preguntas sobre QUÉ TRÁMITES hay disponibles
        if any(p in query_lower for p in ['que tramites', 'qué trámites', 'tipos de tramites', 'tramites disponibles', 'que servicios', 'qué servicios', 'catalogo', 'catálogo']):
            return """📋 *TRÁMITES DISPONIBLES en Acapulco:*

• *LICENCIAS Y PERMISOS*
  - Licencia de funcionamiento
  - Licencia de construcción
  - Licencia de conducir
  - Permiso de subdivisión

• *CONSTANCIAS*
  - Constancia de uso de suelo
  - Constancia de alineamiento
  - Constancia de servicios

• *REGISTROS*
  - Registro de obras
  - Registro de predios

• *AUTORIZACIONES*
  - Autorización de eventos
  - Autorización de anuncios

• *OTROS*
  - Cambio de domicilio
  - Factibilidad de uso de suelo

📝 *Pregunta por el trámite específico* y te doy los detalles completos."""
        
        # Preguntas sobre CÓMO INICIAR o QUÉ NECESITA
        if any(p in query_lower for p in ['como iniciar', 'cómo iniciar', 'como empezar', 'cómo empezar', 'por donde empiezo', 'qué necesito para empezar', 'primer paso']):
            return """📝 *¿CÓMO INICIAR UN TRÁMITE?*

1. *Identifica* el trámite que necesitas
2. *Pregunta* al bot por ese trámite
3. *Reúne* los requisitos que te indique
4. *Acude* al área correspondiente
5. *Paga* si tiene costo
6. *Espera* el tiempo de resolución

📋 *Puedes empezar preguntando:*
• "¿Qué trámites hay?"
• "licencia de funcionamiento"
• "constancia de uso de suelo"

¿En qué puedo ayudarte?"""
        
        tiene_pregunta = '?' in query_lower or query_lower.startswith('como') or query_lower.startswith('que') or query_lower.startswith('necesito') or query_lower.startswith('quiero')
        
        if tiene_pregunta:
            if 'horario' in query_lower or 'hora' in query_lower:
                return "📅 *Horarios de atención:*\n\n• Lunes a viernes\n• Horario: 9:00 a 17:00 hrs\n\n📝 *Nota:* Algunos trámites requieren cita previa."
            
            if 'donde' in query_lower or 'ubicacion' in query_lower or 'direccion' in query_lower:
                return "📍 *Ubicación:*\n\n• Palacio Municipal de Acapulco\n• Centro, Acapulco de Juárez, Guerrero\n\nPregunta por el trámite específico."
            
            if 'cuesto' in query_lower or 'precio' in query_lower or query_lower.startswith('cuanto') or query_lower.startswith('cuánto'):
                return "💰 *Acerca del costo:*\n\nLos costos varían según el trámite.\n\nMenciona el trámite específico y te diré el costo."
            
            if 'necesito' in query_lower or 'requisitos' in query_lower or 'documentos' in query_lower or 'papeles' in query_lower:
                return "📄 *Acerca de requisitos:*\n\nLos requisitos varían según el trámite.\n\nMenciona el trámite específico y te diré los requisitos."
            
            if 'tiempo' in query_lower or 'tarda' in query_lower or 'cuanto tiempo' in query_lower:
                return "⏱️ *Acerca del tiempo:*\n\nEl tiempo varía según el trámite.\n\nMenciona el trámite específico."
            
            if query_lower.startswith('como') or 'modalidad' in query_lower or 'presencial' in query_lower or 'virtual' in query_lower or 'linea' in query_lower:
                return "🖥️ *Acerca de la modalidad:*\n\n• Presencial: Acudiendo a las oficinas\n• En línea: Por internet (algunos trámites)\n• Ambos: Puedes elegir\n\nMenciona el trámite específico."
        
        if any(p in query_lower for p in ['hola', 'buenas', 'hello', 'hi', 'buenos días']):
            return "¡Hola! 👋\n\nSoy el bot de información de trámites de Acapulco.\n\nPregúntame directamente sobre el trámite que necesitas. Por ejemplo:\n• \"licencia de funcionar\"\n• \"constancia de suelo\"\n• \"permiso de construcción\"\n\n¿En qué puedo ayudarte?"
        
        return None

    def format_tramite(self, t):
        lines = [f"📋 {t['nombre']}", ""]
        
        if t['area']:
            lines.append(f"🏛️ ÁREA: {t['area']}")
        
        if t['municipio']:
            lines.append(f"📍 LUGAR: {t['municipio']}")
        
        if t['informacion']:
            lines.append(f"📝 QUÉ ES: {t['informacion']}")
        
        if t['requisitos']:
            lines.append(f"📄 REQUISITOS:")
            req_lines = t['requisitos'].replace('•', '\n•').split('\n')
            for r in req_lines[:15]:
                if r.strip():
                    lines.append(f"   • {r.strip()[:100]}")
        
        if t['costo']:
            lines.append(f"💰 COSTO: {t['costo']}")
        
        if t['tiempo']:
            lines.append(f"⏱️ TIEMPO: {t['tiempo']}")
        
        if t['modalidad']:
            lines.append(f"🖥️ CÓMO: {t['modalidad']}")
        
        if t['vigencia']:
            lines.append(f"📅 VIGENCIA: {t['vigencia']}")
        
        return "\n".join(lines)

    def format_tramite_info_only(self, t, info_type):
        if info_type == 'costo':
            if t['costo']:
                return f"💰 COSTO para {t['nombre']}:\n{t['costo']}"
            return "No tengo información del costo."
        
        elif info_type == 'requisitos':
            if t['requisitos']:
                return f"📄 REQUISITOS para {t['nombre']}:\n{t['requisitos'][:500]}..."
            return "No tengo información de requisitos."
        
        elif info_type == 'tiempo':
            if t['tiempo']:
                return f"⏱️ TIEMPO para {t['nombre']}:\n{t['tiempo']}"
            return "No tengo información del tiempo."
        
        elif info_type == 'modalidad':
            if t['modalidad']:
                return f"🖥️ MODALIDAD para {t['nombre']}:\n{t['modalidad']}"
            return "No tengo información de la modalidad."
        
        elif info_type == 'ubicacion':
            return f"📍 UBICACIÓN para {t['nombre']}:\n{t['area']}\n{t['municipio']}"
        
        return "No tengo esa información."

    def format_list(self, tramites):
        if not tramites:
            return self._no_encontrado()
        
        if len(tramites) == 1:
            return self.format_tramite(tramites[0])
        
        lines = ["📋 Selecciona un trámite:", ""]
        for i, t in enumerate(tramites, 1):
            lines.append(f"{i}. {t['nombre'][:50]}")
        
        lines.append("")
        lines.append("📝 Escribe el NÚMERO para detalles o pregunta algo más.")
        return "\n".join(lines)

    def _no_encontrado(self):
        return """❓ No encontré ese trámite.

📋 *Algunos trámites populares:*
• Licencia de funcionamiento
• Constancia de uso de suelo
• Licencia de construcción
• Permiso de conducir

📝 *Prueba preguntando:*
• "¿Qué trámites hay?"
• "licencia de funcionar"
• "constancia de suelo"

¿En qué puedo ayudarte?"""

    def get_by_number(self, text):
        try:
            num = int(text.strip())
            if 0 < num <= len(self.last_results):
                return self.format_tramite(self.last_results[num - 1])
        except:
            pass
        return None

    def chat(self, text, first_message=False):
        if first_message or not text.strip():
            return INTRO_MESSAGE
        
        query_lower = text.lower()
        
        # 1. Respuesta numérica
        result = self.get_by_number(text)
        if result:
            if self.last_results:
                self.last_tramite_name = self.last_results[0]['nombre']
            self.last_results = []
            return result
        
        # 2. Preguntas de seguimiento sobre el ÚLTIMO trámite
        if self.last_tramite_name:
            tramite = self.get_tramite_by_name(self.last_tramite_name)
            if tramite:
                es_costo = any(p in query_lower for p in ['cuesto', 'precio', 'cuánto', 'cuesta', 'vale'])
                es_requisitos = any(p in query_lower for p in ['requisitos', 'documentos', 'papeles', 'qué necesito'])
                es_tiempo = any(p in query_lower for p in ['tiempo', 'tarda', 'cuánto tiempo'])
                es_modalidad = any(p in query_lower for p in ['modalidad', 'presencial', 'virtual', 'en línea', 'cómo'])
                es_ubicacion = any(p in query_lower for p in ['dónde', 'ubicación', 'dirección'])
                
                if es_costo:
                    return self.format_tramite_info_only(tramite, 'costo')
                elif es_requisitos:
                    return self.format_tramite_info_only(tramite, 'requisitos')
                elif es_tiempo:
                    return self.format_tramite_info_only(tramite, 'tiempo')
                elif es_modalidad:
                    return self.format_tramite_info_only(tramite, 'modalidad')
                elif es_ubicacion:
                    return self.format_tramite_info_only(tramite, 'ubicacion')
        
        # 3. Respuestas genéricas
        generic_response = self.search_horario(text)
        if generic_response:
            self.last_results = []
            return generic_response
        
        # 4. Buscar en trámites
        results = self.search(text)
        
        if not results:
            return self._no_encontrado()
        
        # Guardar el último trámite
        self.last_tramite_name = results[0]['nombre']
        self.last_results = results
        
        if len(results) == 1:
            return self.format_tramite(results[0])
        
        return self.format_list(results)


chatbot_instance = Chatbot()


def process_message(message, first=False):
    return chatbot_instance.chat(message, first)