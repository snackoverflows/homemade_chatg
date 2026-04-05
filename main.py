from chatbot import generar_respuesta

historial = []

print("Chat iniciado. Escribe 'salir' para terminar.\n")

while True:
    user_input = input("Tú: ")

    if user_input.lower() == "salir":
        break

    historial.append({"role": "user", "content": user_input})

    respuesta = generar_respuesta(historial)
    print(f"AmigoBot: {respuesta}\n")

    historial.append({"role": "assistant", "content": respuesta})