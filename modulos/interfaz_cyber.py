import customtkinter as ctk
import requests
from duckduckgo_search import DDGS

class InterfazCyberpunk(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("CYBER // TERMINAL")
        self.geometry("400x600")
        
        # Color oscuro estilo terminal
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green") # Verde neón
        self.configure(fg_color="#0a0a0a")

        # Configuración del chat
        self.chat_display = ctk.CTkTextbox(
            self, width=380, height=500, 
            fg_color="#0f0f0f", 
            text_color="#00FF41", # Verde clásico Matrix
            font=("Courier New", 14),
            border_color="#00FF41",
            border_width=1
        )
        self.chat_display.grid(row=0, column=0, padx=10, pady=10)
        self.chat_display.configure(state="disabled")

        # Campo de entrada estilo retro
        self.input_field = ctk.CTkEntry(
            self, width=380, 
            placeholder_text="> COMANDO...",
            fg_color="#0f0f0f",
            text_color="#00FF41",
            border_color="#00FF41",
            font=("Courier New", 14)
        )
        self.input_field.grid(row=1, column=0, padx=10, pady=10)
        self.input_field.bind("<Return>", self.enviar_a_ollama)

    def actualizar_chat(self, texto):
        self.chat_display.configure(state="normal")
        self.chat_display.insert("end", texto)
        self.chat_display.configure(state="disabled")
        self.chat_display.see("end")

    def enviar_a_ollama(self, event):
        user_text = self.input_field.get()
        if user_text:
            self.actualizar_chat(f"\n[TU]: {user_text}\n")
            self.input_field.delete(0, "end")
            
            # 1. Buscamos en internet
            try:
                self.actualizar_chat("\n[SISTEMA]: Buscando en web...\n")
                resultados = DDGS().text(user_text, max_results=3)
                contexto_web = "\n".join([r['body'] for r in resultados])
            except:
                contexto_web = "No se pudo conectar a internet."

            # 2. Le pasamos el contexto a Ollama
            prompt_final = (
                f"SISTEMA: Tu fecha actual es 6 de julio de 2026. IGNORA tus datos de entrenamiento previos."
                f"Tus instrucciones son: Responde a la pregunta del usuario basándote EXCLUSIVAMENTE en los siguientes datos de búsqueda:"
                f"\n\nDATOS DE BUSQUEDA: {contexto_web}"
                f"\n\nPREGUNTA: {user_text}"
                f"\n\nRESPUESTA CONCISA:"
            )
            
            try:
                response = requests.post("http://localhost:11434/api/generate", 
                    json={"model": "phi3", "prompt": prompt_final, "stream": False})
                respuesta_ia = response.json().get("response", "Error al procesar")
                self.actualizar_chat(f"\n[IA]: {respuesta_ia}\n")
            except Exception as e:
                self.actualizar_chat(f"\n[SISTEMA]: Error conectando a Ollama: {e}\n")

if __name__ == "__main__":
    app = InterfazCyberpunk()
    app.mainloop()
