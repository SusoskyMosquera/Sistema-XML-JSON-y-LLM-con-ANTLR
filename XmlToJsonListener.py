# Archivo: XmlToJsonListener.py

import json
from antlr4 import *
# Asegúrate de que los nombres de importación coincidan con tus archivos generados
from XMLParser import XMLParser
from XMLParserListener import XMLParserListener

class XmlToJsonListener(XMLParserListener):
    """
    Un Listener de ANTLR que construye una estructura (dict) de Python
    a partir de un árbol de análisis XML, lista para ser serializada a JSON.
    """

    def __init__(self):
        self.root = None  # El resultado final (el dict raíz)
        self.stack = []   # Pila de (tag_name, dict) para anidamiento

    def _add_to_parent(self, parent_dict, key, value):
        """
        Helper para añadir un valor a un diccionario padre.
        Maneja la lógica de conversión a array si la clave ya existe.
        """
        if key not in parent_dict:
            # La clave es nueva, se añade directamente
            parent_dict[key] = value
        else:
            # La clave ya existe, se necesita un array
            current_val = parent_dict[key]
            if isinstance(current_val, list):
                # Ya es una lista, solo se añade
                current_val.append(value)
            else:
                # No es una lista, se crea una nueva con el valor antiguo y el nuevo
                parent_dict[key] = [current_val, value]

    # --- Métodos del Listener sobreescritos ---

    def enterElement(self, ctx: XMLParser.ElementContext):
        # Se llama al entrar a un tag (ej. '<elemento ...>')
        
        # 1. Crear el nuevo objeto (dict) para este elemento
        new_obj = {}

        # 2. Procesar atributos
        for attr in ctx.attribute():
            attr_name = '@' + attr.Name().getText()  # Prefijo '@'
            attr_val = attr.STRING().getText()[1:-1] # Quitar comillas
            new_obj[attr_name] = attr_val

        # 3. Apilar el objeto actual
        # Se guarda el tag_name para usarlo en exitElement
        tag_name = ctx.Name(0).getText()
        self.stack.append((tag_name, new_obj))

    def exitElement(self, ctx: XMLParser.ElementContext):
        # Se llama al salir de un tag (ej. '</elemento>')
        
        # 1. Sacar el objeto completado de la pila
        tag_name, completed_obj = self.stack.pop()

        # 2. Simplificación: Si el objeto solo tiene texto,
        #    se reemplaza el objeto por el string de texto.
        final_val = completed_obj
        keys = completed_obj.keys()
        if len(keys) == 1 and '#text' in keys:
            final_val = completed_obj['#text']
        elif not keys:
            # Elemento vacío (ej. <tag/>)
            final_val = "" 

        # 3. Añadir el objeto/valor completado a su padre
        if self.stack:
            # Si la pila no está vacía, el padre es el nuevo tope
            parent_tag, parent_obj = self.stack[-1]
            self._add_to_parent(parent_obj, tag_name, final_val)
        else:
            # Si la pila está vacía, este es el elemento raíz
            self.root = {tag_name: final_val}

    def enterChardata(self, ctx: XMLParser.ChardataContext):
        # Se llama al encontrar texto (chardata)
        text = ctx.getText().strip()

        if text and self.stack:
            # Añadir el texto al objeto actual (el tope de la pila)
            current_tag, current_obj = self.stack[-1]
            # Usamos _add_to_parent para manejar texto mixto (ej. <a>texto <b>b</b> más texto</a>)
            self._add_to_parent(current_obj, '#text', text)

    def get_json_string(self, indent=4):
        """
        Retorna el resultado como un string JSON formateado.
        """
        if self.root:
            return json.dumps(self.root, indent=indent, ensure_ascii=False)
        return "{}"