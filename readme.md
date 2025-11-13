
# XML LLM Prompt Engine (con ANTLR)

Proyecto de aplicación de escritorio en Python que demuestra cómo usar ANTLR para crear un "lenguaje de *prompting*" personalizado basado en XML. La aplicación permite a un usuario escribir una solicitud a un LLM (Modelo de Lenguaje Grande) usando una sintaxis XML definida, la cual es analizada, convertida a JSON y luego ejecutada contra una API de IA (Google Gemini).

## 🚀 Características

  * **Interfaz Gráfica Moderna:** Construida con [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) para un aspecto oscuro y minimalista.
  * **Lenguaje de Prompt Personalizado:** Define un "contrato" claro para las solicitudes de IA usando una sintaxis XML simple.
  * **Análisis con ANTLR:** Utiliza un Lexer (`XMLLexer`) y un Parser (`XMLParser`) generados por ANTLR para analizar sintácticamente la entrada XML.
  * **Transformación de Árbol:** Emplea un `XmlToJsonListener` personalizado para recorrer el árbol de análisis (Parse Tree) y convertirlo a una estructura de datos Python (diccionario/JSON).
  * **Depuración Intermedia:** Muestra la salida JSON intermedia en un panel separado, permitiendo ver exactamente lo que el *parser* ha entendido.
  * **Integración de LLM:** Se conecta a la API de Google Gemini para ejecutar el *prompt* extraído.
  * **Manejo de Errores Interactivo:** Un `GuiErrorListener` personalizado captura errores de sintaxis XML en tiempo real y los muestra en la GUI, en lugar de fallar en la consola.

-----

## 🛠️ Arquitectura y Flujo de Datos

El proyecto separa claramente el análisis de la lógica de negocio.

1.  **Entrada (GUI):** El usuario escribe un *prompt* en formato XML en el panel izquierdo.
2.  **Análisis (ANTLR):**
      * `XMLLexer` convierte el texto en *tokens* (ej. `OPEN`, `NAME`, `CLOSE`).
      * `XMLParser` valida que los *tokens* sigan las reglas de la gramática y construye un **Árbol de Análisis** (Parse Tree) en memoria.
      * `GuiErrorListener` captura cualquier error de sintaxis (ej. `<tag> sin cierre`) durante este paso.
3.  **Transformación (Listener):**
      * Un `ParseTreeWalker` recorre el Árbol de Análisis.
      * `XmlToJsonListener` "escucha" los eventos (ej. `enterElement`) y construye un diccionario de Python.
      * El diccionario se convierte a un *string* JSON y se muestra en el panel central.
4.  **Ejecución (Lógica de Negocio):**
      * El diccionario Python (extraído del JSON) se pasa al `llm_service`.
      * El servicio extrae el `model` y el `prompt`.
      * Realiza una llamada de red a la API de Google.
5.  **Salida (GUI):** La respuesta de texto del LLM se muestra en el panel derecho.

-----

## ⚙️ Configuración y Ejecución

Sigue estos pasos para poner en marcha el proyecto.

### 1\. Prerrequisitos

  * Python 3.7+
  * Kit de Desarrollo de Java (JDK) (para ejecutar la herramienta `.jar` de ANTLR)

### 2\. Instalación

1.  **Clona o descarga el proyecto** en una carpeta local.

2.  **Crea un entorno virtual** y actívalo:

    ```bash
    python -m venv venv
    venv\Scripts\activate
    ```

3.  **Instala las bibliotecas de Python:**

    ```bash
    pip install -r requirements.txt
    ```

### 4\. Ejecutar la Aplicación

¡Ya está todo listo\!

```bash
python main.py
```

-----

## 📂 Estructura del Proyecto

```
/mi_proyecto
│
├── .venv/                         # Entorno virtual
│
├── antlr-4.x.x-complete.jar       # Herramienta ANTLR (la descargas)
│
├── XMLLexer.g4                    # Gramática Lexer (define los tokens)
├── XMLParser.g4                   # Gramática Parser (define la estructura)
│
├── XMLLexer.py                    # (Generado por ANTLR)
├── XMLParser.py                   # (Generado por ANTLR)
├── XMLParserListener.py           # (Generado por ANTLR)
│
├── XmlToJsonListener.py           # Convierte el Árbol a JSON
├── GuiErrorListener.py            # Captura errores de sintaxis
├── llm_service.py                 # Se conecta a la API de Google
│
└── main.py                  # Aplicación principal y GUI
```

## 📝 Ejemplo de Entrada XML

Usa este formato en el panel izquierdo de la aplicación:

```xml
<llm_request>
    <model>gemini-1.5-pro-latest</model>
    
    <prompt>
Escribe un poema corto sobre un programador 
y su compilador que se queja mucho.
    </prompt>
    
    <config>
        <temperature>0.8</temperature>
        <max_tokens>200</max_tokens>
    </config>
    
</llm_request>
```