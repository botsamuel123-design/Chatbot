"""
WhatsApp Bot - Version actualizada
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import sys
import os

# Agregar directorio actual
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

# Importar el chatbot
from chatbot import process_message

def main():
    print("=" * 50)
    print("WhatsApp Bot - Tramites")
    print("=" * 50)
    print()
    print("1. Abriendo WhatsApp Web...")
    print("2. Escanea el QR Code")
    print("3. Presiona ENTER cuando estes conectado")
    print()
    input("Presiona ENTER para continuar...")
    
    # Iniciar Chrome
    driver = webdriver.Chrome()
    driver.get("https://web.whatsapp.com/")
    
    print("Esperando conexion...")
    input("Presiona ENTER cuando el QR este escaneado y Connected...")
    
    print()
    print("Bot activo! Esperando mensajes...")
    print("Ctrl+C para salir")
    print()
    
    ultimo_mensaje = ""
    
    while True:
        try:
            time.sleep(3)
            
            # Buscar mensajes nuevos - selectores actualizados
            try:
                # Intentar diferentes selectores
                contenedor = driver.find_element(By.CSS_SELECTOR, "#main > div > div")
                mensajes = contenedor.find_elements(By.CSS_SELECTOR, "div.message-item")
                
                if mensajes:
                    ultimo = mensajes[-1]
                    texto = ultimo.text
                    
                    if texto != ultimo_mensaje and len(texto) > 2:
                        print(f"\nNuevo mensaje: {texto[:50]}")
                        ultimo_mensaje = texto
                        
                        # Procesar con el bot
                        respuesta = process_message(texto)
                        print(f"Bot responde: {respuesta[:50]}...")
                        
                        # Enviar respuesta
                        try:
                            campo = driver.find_element(By.CSS_SELECTOR, "div[contenteditable='true'][data-tab='10']")
                            campo.send_keys(respuesta)
                            time.sleep(0.5)
                            
                            # Buscar boton enviar
                            boton = driver.find_element(By.CSS_SELECTOR, "button span[data-icon='send']")
                            boton.click()
                            print("Enviado!")
                        except Exception as e:
                            print(f"Error al enviar: {e}")
            except:
                pass
                
        except KeyboardInterrupt:
            print("\nCerrando bot...")
            break
        except Exception as e:
            print(f"Error: {e}")
    
    driver.quit()
    print("Bot cerrado!")

if __name__ == "__main__":
    main()