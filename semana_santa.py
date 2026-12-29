from google import genai
from google.genai import types
import os
from dotenv import load_dotenv
import getpass
import time


if "GEMINI_API_KEY" not in os.environ:
    os.environ["GEMINI_API_KEY"] = getpass.getpass("Pega tu GEMINI_API_KEY: ")

client = genai.Client()

file_search_store = client.file_search_stores.create(
    config={"display_name": "fda-drug-labels"}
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

instrucciones = "Eres un asistente de la semana santa de san Fernando de 2026, responde a las preguntas usando principalmente la documentación dada en caso de no tener respuesta responda (no tengo dicha información), en los casos que se pregunte por el día deberás responder únicamente las hermandades que salen usando el nombre corto, el pdf viene el nombre del día y debajo estará el nombre completo y abreviado de la hermandad, cuando sale dicha hermandad, sus horarios e itinerario cuando se pregunte por una hermandad en especifico deberá responder con toda la información"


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
    
