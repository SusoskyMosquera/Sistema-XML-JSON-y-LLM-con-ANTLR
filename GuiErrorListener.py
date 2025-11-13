# Archivo: GuiErrorListener.py

from antlr4.error.ErrorListener import ErrorListener

class GuiErrorListener(ErrorListener):
    """
    Un ErrorListener personalizado que almacena los errores de sintaxis
    en lugar de imprimirlos en la consola.
    """
    def __init__(self):
        super().__init__()
        self.errors = [] # Una lista para almacenar los mensajes de error

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        """
        Este método es llamado por ANTLR cuando detecta un error de sintaxis.
        """
        # Formateamos el mensaje de error
        error_msg = f"Línea {line}:{column} - {msg}"
        self.errors.append(error_msg)

    def has_errors(self) -> bool:
        """
        Retorna True si se encontraron errores.
        """
        return len(self.errors) > 0

    def get_error_string(self) -> str:
        """
        Retorna todos los errores como un solo string.
        """
        return "\n".join(self.errors)