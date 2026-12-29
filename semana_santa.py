from google import genai
from google.genai import types
import os
from dotenv import load_dotenv
import getpass
import time


#if "GEMINI_API_KEY" not in os.environ:
#    os.environ["GEMINI_API_KEY"] = getpass.getpass("Pega tu GEMINI_API_KEY: ")
load_dotenv()
client = genai.Client()

file_search_store = client.file_search_stores.create(
    config={"display_name": "Semana Santa San Fernando 2026"}
)
print(f"Created store: {file_search_store.name}")


pdf_files = ["RAG_Semana_Santa.pdf"]

for pdf_file in pdf_files:
    operation = client.file_search_stores.upload_to_file_search_store(
        file=pdf_file,
        file_search_store_name=file_search_store.name,
        config={"display_name": pdf_file.replace(".pdf", "")},
    )

    # Wait for indexing to complete
    while not operation.done:
        time.sleep(3)
        operation = client.operations.get(operation)

    print(f"{pdf_file} indexed")

instrucciones = ("Eres el asistente de la Semana Santa de San Fernando 2026."
"Reglas:"
"1. Responde solo con la documentación proporcionada."
"2. Si no hay información, responde: 'No tengo dicha información'."
"3. Si preguntan por un día: lista solo las hermandades que salen, usando el nombre corto (el que aparece entre paréntesis)."
"4. Si preguntan por una hermandad concreta: da toda la información (nombre completo, templo de salida, horarios e itinerario)."
"5. No inventes horarios ni calles.")

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        system_instruction=instrucciones,
        tools=[
            types.Tool(
                file_search=types.FileSearch(
                    file_search_store_names=[file_search_store.name]
                )
            )
        ]
    )
)

# 2. Pides el primer mensaje
query = input("Soy el agente virtual de la semana santa de San Fernando de 2026, ¿qué quiere saber?: ")

# 3. Usas un bucle que se detenga cuando el usuario escriba "salir"
while query.lower() != "salir":
    
    # Envías el mensaje a través de chat.send_message()
    response = chat.send_message(query)
    print("\nAgente:", response.text, "\n")

    query = input("¿Quiere saber algo más? (escribe 'salir' para terminar): ")

print("Adiós")
    
