"""
WhatsApp Bot simple
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
from chatbot import process_message

print("WhatsApp Bot - Tramites")
print("=" * 40)

print("Abriendo WhatsApp Web...")
driver = webdriver.Chrome()
driver.get('https://web.whatsapp.com/')

print("QR Code aparecera en pantalla.")
print("ESCANEA el QR Code con tu WhatsApp")
print("Presiona ENTER cuando estes conectado...")

input()

print("Conectado! Bot listo.")
print("Ctrl+C para salir")

last_msg = ""

while True:
    try:
        time.sleep(2)
        msgs = driver.find_elements(By.CSS_SELECTOR, ".message")
        if msgs:
            letzte = msgs[-1]
            txt = letzte.text
            if txt != last_msg and len(txt) > 2:
                print(f"Mensaje: {txt[:50]}")
                last_msg = txt
                
                respuesta = process_message(txt)
                print(f"Respuesta: {respuesta[:50]}...")
                
                try:
                    campo = driver.find_element(By.CSS_SELECTOR, "div[contenteditable='true']")
                    campo.send_keys(respuesta)
                    
                    boton = driver.find_element(By.CSS_SELECTOR, "span[data-testid='send']")
                    boton.click()
                    print("Enviado!")
                except Exception as e:
                    print(f"Error: {e}")
    except KeyboardInterrupt:
        break
    except:
        pass

driver.quit()
print("Hasta luego!")