import customtkinter as ctk
from tkinter import messagebox
import traceback
import threading
import json
from antlr4 import *
from XMLLexer import XMLLexer
from XMLParser import XMLParser
from XmlToJsonListener import XmlToJsonListener
from GuiErrorListener import GuiErrorListener 
from llm_service import get_llm_service

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class XMLConverterApp(ctk.CTk):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.llm_service = get_llm_service()

        self.title("XML LLM Requester (con ANTLR)")
        # --- 1. Hacer la ventana más ancha ---
        self.geometry("1500x700")
        self.minsize(800, 500) 

        # --- 2. Configurar el Grid para 3 columnas ---
        self.grid_columnconfigure((0, 1, 2), weight=1) # 3 columnas
        self.grid_rowconfigure(1, weight=1) 

        # --- Panel 1: Título XML ---
        self.label_xml = ctk.CTkLabel(self, text="Entrada XML (Request)", font=ctk.CTkFont(size=16, weight="bold"))
        self.label_xml.grid(row=0, column=0, padx=(20, 10), pady=(20, 10), sticky="w")

        # --- Panel 2: Título JSON ---
        self.label_json = ctk.CTkLabel(self, text="Salida JSON (ANTLR)", font=ctk.CTkFont(size=16, weight="bold"))
        self.label_json.grid(row=0, column=1, padx=10, pady=(20, 10), sticky="w")
        
        # --- Panel 3: Título LLM ---
        self.label_llm = ctk.CTkLabel(self, text="Salida LLM (Response)", font=ctk.CTkFont(size=16, weight="bold"))
        self.label_llm.grid(row=0, column=2, padx=(10, 20), pady=(20, 10), sticky="w")

        # --- Configuración de la fuente ---
        font_editor = ctk.CTkFont(family="monospace", size=14)

        # --- Panel 1: Texto XML ---
        self.xml_input = ctk.CTkTextbox(self, wrap="word", font=font_editor, undo=True)
        self.xml_input.grid(row=1, column=0, padx=(20, 10), pady=10, sticky="nsew")

        # --- Panel 2: Texto JSON (Nuevo) ---
        self.json_output = ctk.CTkTextbox(self, wrap="word", font=font_editor)
        self.json_output.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")
        self.json_output.configure(state="disabled") # Solo lectura

        # --- Panel 3: Texto LLM ---
        self.llm_output = ctk.CTkTextbox(self, wrap="word", font=font_editor)
        self.llm_output.grid(row=1, column=2, padx=(10, 20), pady=10, sticky="nsew")
        self.llm_output.configure(state="disabled") # Solo lectura

        # --- Frame de Botones ---
        self.button_frame = ctk.CTkFrame(self, fg_color="transparent") 
        # --- 3. Expandir botones a 3 columnas ---
        self.button_frame.grid(row=2, column=0, columnspan=3, padx=20, pady=(10, 20), sticky="ew")

        self.convert_button = ctk.CTkButton(self.button_frame, text="Ejecutar Prompt", width=140, height=40,
                                            font=ctk.CTkFont(size=14, weight="bold"),
                                            command=self.start_llm_request_thread)
        self.convert_button.pack(side="left", padx=(0, 10), pady=10) 

        self.clear_button = ctk.CTkButton(self.button_frame, text="Limpiar", width=140, height=40,
                                          fg_color="gray50", hover_color="gray30",
                                          command=self.clear_fields)
        self.clear_button.pack(side="left", padx=10, pady=10)

        self.insert_sample_xml()
        
        if not self.llm_service:
            messagebox.showwarning("Clave API Faltante", 
                                   "La variable de entorno GOOGLE_API_KEY no está configurada.\n"
                                   "El servicio LLM no funcionará.")

    def insert_sample_xml(self):
        sample = """<llm_request>
    <model>gemini-2.5-flash</model>
    
    <prompt>
Escribe un poema corto sobre un programador 
y su compilador.
    </prompt>
    
    <config>
        <temperature>0.8</temperature>
    </config>
    
</llm_request>
"""
        self.xml_input.insert("1.0", sample)

    def clear_fields(self):
        self.xml_input.delete("1.0", "end")
        
        # --- 4. Limpiar los 2 paneles de salida ---
        self.json_output.configure(state="normal")
        self.json_output.delete("1.0", "end")
        self.json_output.configure(state="disabled")

        self.llm_output.configure(state="normal")
        self.llm_output.delete("1.0", "end")
        self.llm_output.configure(state="disabled")
        
        self.insert_sample_xml()

    def show_llm_output(self, message):
        """Helper para mostrar texto en el panel de LLM (derecha)"""
        self.llm_output.configure(state="normal")
        self.llm_output.delete("1.0", "end")
        self.llm_output.insert("1.0", message)
        self.llm_output.configure(state="disabled")

    def show_json_output(self, json_string):
        """Helper para mostrar texto en el panel JSON (centro)"""
        self.json_output.configure(state="normal")
        self.json_output.delete("1.0", "end")
        self.json_output.insert("1.0", json_string)
        self.json_output.configure(state="disabled")

    def start_llm_request_thread(self):
        """Inicia la solicitud en un hilo separado para no congelar la GUI"""
        self.convert_button.configure(state="disabled", text="Procesando...")
        
        # Limpiar paneles al iniciar
        self.show_json_output("Procesando XML...")
        self.show_llm_output("Procesando solicitud...")
        
        request_thread = threading.Thread(target=self.run_llm_request)
        request_thread.daemon = True
        request_thread.start()

    def run_llm_request(self):
        """Función que corre en el hilo (contiene toda la lógica)"""
        
        if not self.llm_service:
            self.show_llm_output("Error: El servicio LLM no está configurado (Falta GOOGLE_API_KEY).")
            self.convert_button.configure(state="normal", text="Ejecutar Prompt")
            return

        xml_text = self.xml_input.get("1.0", "end")
        
        if not xml_text.strip():
            messagebox.showwarning("Entrada Vacía", "El campo XML está vacío.")
            self.convert_button.configure(state="normal", text="Ejecutar Prompt")
            return

        try:
            # --- FASE 1: ANÁLISIS (ANTLR) ---
            input_stream = InputStream(xml_text)
            error_listener = GuiErrorListener()
            
            lexer = XMLLexer(input_stream)
            lexer.removeErrorListeners()
            lexer.addErrorListener(error_listener)
            
            stream = CommonTokenStream(lexer)
            
            parser = XMLParser(stream)
            parser.removeErrorListeners()
            parser.addErrorListener(error_listener)
            
            tree = parser.document()

            if error_listener.has_errors():
                error_messages = error_listener.get_error_string()
                self.show_json_output("--- ERROR ---")
                self.show_llm_output(f"Errores de sintaxis XML:\n\n{error_messages}")
                return 

            # --- FASE 2: TRANSFORMACIÓN JSON (Listener) ---
            listener = XmlToJsonListener()
            walker = ParseTreeWalker()
            walker.walk(listener, tree)
            
            # --- 2b. Mostrar el JSON en el panel central ---
            json_string = listener.get_json_string()
            self.show_json_output(json_string) # ¡NUEVO!

            # --- FASE 3: EXTRACCIÓN (para el LLM) ---
            request_data = listener.root.get("llm_request")

            if not request_data:
                self.show_llm_output("Error: El XML es válido, pero no contiene <llm_request>.\n\nEl JSON fue generado, pero no se puede llamar al LLM.")
                return

            model_name = request_data.get("model", "gemini-1.5-pro-latest")
            prompt_text = request_data.get("prompt")

            if not prompt_text:
                self.show_llm_output("Error: El XML no contiene <prompt>.\n\nEl JSON fue generado, pero no se puede llamar al LLM.")
                return

            # --- FASE 4: EJECUCIÓN (LLM) ---
            self.show_llm_output("Llamando al LLM...")
            llm_response = self.llm_service.execute_prompt(model_name, prompt_text)
            
            # --- FASE 5: MOSTRAR RESULTADO LLM ---
            self.show_llm_output(llm_response)

        except Exception as e:
            error_msg = f"Error Inesperado:\n\n{traceback.format_exc()}"
            self.show_llm_output(error_msg)
        
        finally:
            self.convert_button.configure(state="normal", text="Ejecutar Prompt")

if __name__ == "__main__":
    app = XMLConverterApp()
    app.mainloop()