import re
import unicodedata


class NLPProcessor:

    def limpiar_texto(self, texto):
        if not texto:
            return ""
        texto = texto.strip().lower()
        texto = "".join(
            c for c in unicodedata.normalize("NFKD", texto)
            if not unicodedata.combining(c)
        )
        texto = re.sub(r"[^a-z0-9\s]", " ", texto)
        texto = re.sub(r"\s+", " ", texto).strip()
        return texto

    def tokenizar(self, texto):
        limpio = self.limpiar_texto(texto)
        if not limpio:
            return []
        return limpio.split(" ")

    def normalizar(self, texto):
        return self.limpiar_texto(texto)


nlp = NLPProcessor()
