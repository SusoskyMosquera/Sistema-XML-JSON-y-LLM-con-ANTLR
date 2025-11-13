# Archivo: llm_service.py

import google.generativeai as genai
import os
from dotenv import load_dotenv  

class LLMService:
    def __init__(self, api_key):
        if not api_key:
            raise ValueError("Se requiere una clave API para el servicio LLM.")
        
        genai.configure(api_key=api_key)
        self.model = None # Se inicializará en la solicitud

    def execute_prompt(self, model_name: str, prompt_text: str) -> str:
        """
        Ejecuta un prompt en el modelo de lenguaje especificado.
        """
        try:
            # Inicializa el modelo
            self.model = genai.GenerativeModel(model_name)
            
            # Genera el contenido
            response = self.model.generate_content(prompt_text)
            
            return response.text
        
        except Exception as e:
            # Manejo de errores de la API (ej. clave inválida, modelo no existe)
            return f"Error al llamar a la API de LLM: {str(e)}"

# --- Función helper para inicializar el servicio ---
def get_llm_service():
    """
    Carga la clave API desde las variables de entorno.
    """
    # IMPORTANTE: Configura tu clave API como una variable de entorno
    # llamada "GOOGLE_API_KEY"
    load_dotenv(dotenv_path=".env") # Carga las variables de entorno desde el archivo .env
    api_key = os.environ.get("GOOGLE_API_KEY") 
    
    if not api_key:
        print("Advertencia: La variable de entorno GOOGLE_API_KEY no está configurada.")
        return None

    return LLMService(api_key=api_key)