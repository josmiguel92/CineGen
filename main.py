# Módulos principales del generador de cortometrajes con IA (MVP)
# Este archivo contendrá toda la lógica para generar el guion,
# los activos visuales y ensamblar el video final.

import json
import os
import subprocess
import google.generativeai as genai
from PIL import Image, ImageDraw

# --- Configuración de API ---
def configurar_api():
    """
    Configura la API de Google Gemini obteniendo la clave desde una variable de entorno.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("No se encontró la variable de entorno GEMINI_API_KEY. Por favor, configúrala.")
    genai.configure(api_key=api_key)
    print("✅ API de Gemini configurada.")

# --- Lector de Prompts ---
def leer_prompt_de_archivo(ruta_archivo="prompts.txt"):
    """
    Lee el prompt inicial desde un archivo de texto.
    """
    print(f"Leyendo prompt desde '{ruta_archivo}'...")
    with open(ruta_archivo, "r", encoding="utf-8") as f:
        prompt = f.read().strip()
    if not prompt:
        raise ValueError("El archivo de prompts está vacío.")
    print("✅ Prompt leído con éxito.")
    return prompt

# --- Módulo 1: Creación de Guion y Personajes (Llamada a API Real) ---
def generar_guion_y_personajes(prompt_usuario):
    """
    Llama a la API de Gemini para generar un guion estructurado en JSON.
    """
    print("Módulo 1: Llamando a la API de Gemini para generar guion...")

    # Configura el modelo de Gemini
    model = genai.GenerativeModel('gemini-pro')

    # El prompt para la IA, pidiendo una estructura JSON específica
    prompt_completo = f"""
    Basado en la siguiente idea, genera una historia para un cortometraje: "{prompt_usuario}".

    Por favor, devuelve la respuesta en un formato JSON estricto con la siguiente estructura:
    {{
      "personajes": [
        {{
          "nombre": "Nombre del Personaje 1",
          "descripcion": "Descripción física y de personalidad detallada.",
          "prompt_visual": "Prompt de texto a imagen optimizado para un generador como 'Imagen 3' (ej. 'Fotografía de un robot humanoide...')."
        }},
        {{
          "nombre": "Nombre del Personaje 2",
          "descripcion": "Descripción del segundo personaje.",
          "prompt_visual": "Prompt visual para el segundo personaje."
        }}
      ],
      "escenas": [
        {{
          "titulo": "Título de la Escena 1",
          "descripcion": "Descripción detallada de la acción y el entorno en esta escena.",
          "dialogo": "Diálogo si lo hay, o vacío.",
          "prompt_video": "Prompt de texto a video optimizado para un generador como 'Veo', que sea coherente con los personajes y el ambiente."
        }},
        {{
          "titulo": "Título de la Escena 2",
          "descripcion": "Descripción de la segunda escena.",
          "dialogo": "",
          "prompt_video": "Prompt de video para la segunda escena."
        }},
        {{
          "titulo": "Título de la Escena 3",
          "descripcion": "Descripción de la tercera escena.",
          "dialogo": "",
          "prompt_video": "Prompt de video para la tercera escena."
        }}
      ]
    }}
    """

    try:
        response = model.generate_content(prompt_completo)
        # Limpiar y parsear la respuesta JSON
        json_text = response.text.strip().replace("```json", "").replace("```", "")
        guion = json.loads(json_text)
        print("✅ Guion y personajes generados por la API.")
        return guion
    except Exception as e:
        print(f"❌ Error al llamar a la API de Gemini o al parsear JSON: {e}")
        # En caso de error, devolvemos una estructura vacía o de fallback para no detener el flujo
        # Para este MVP, detendremos el flujo si la API falla.
        raise

# --- Módulo 2: Generación de Activos Visuales (Llamada a API Real - Placeholder) ---
def generar_activos_visuales(datos_guion):
    """
    Genera activos visuales.
    - Llama a una API de imágenes (placeholder).
    - Llama a una API de video (placeholder).
    - En un MVP real, se reemplazarían los placeholders con llamadas a las APIs de Imagen y Veo.
    """
    print("\nMódulo 2: Generando activos visuales...")
    rutas_videos = []

    # 1. Generar imágenes de personajes (Placeholder para API de Imagen)
    for i, personaje in enumerate(datos_guion["personajes"]):
        nombre_archivo = f"personaje_{i+1}.png"
        print(f"Llamando a API de Imagen (placeholder) para: {personaje['nombre']} -> {nombre_archivo}")
        # --- INICIO DEL PLACEHOLDER ---
        # En una implementación real, aquí iría la llamada a la API de Imagen:
        # imagen_generada = api_imagen.generate(prompt=personaje['prompt_visual'], api_key=os.getenv("IMAGEN_API_KEY"))
        # with open(nombre_archivo, "wb") as f:
        #     f.write(imagen_generada)
        # Por ahora, creamos una imagen simple como marcador de posición:
        img = Image.new('RGB', (256, 256), color='grey')
        d = ImageDraw.Draw(img)
        d.text((10,10), f"[Placeholder]\n{personaje['nombre']}", fill=(255,255,0))
        img.save(nombre_archivo)
        # --- FIN DEL PLACEHOLDER ---

    # 2. Generar videos de escenas (Placeholder para API de Veo)
    # Usaremos la primera imagen de personaje como base para los videos de placeholder.
    imagen_base = "personaje_1.png"
    for i, escena in enumerate(datos_guion["escenas"]):
        nombre_archivo = f"escena_{i+1}.mp4"
        print(f"Llamando a API de Video (placeholder) para: {escena['titulo']} -> {nombre_archivo}")
        # --- INICIO DEL PLACEHOLDER ---
        # Este método alternativo crea un video a partir de una imagen de entrada,
        # lo que es más robusto que usar el dispositivo virtual lavfi.
        comando = [
            'ffmpeg',
            '-loop', '1',              # Repetir la imagen de entrada
            '-i', imagen_base,          # Imagen de entrada
            '-c:v', 'libx264',          # Codec de video
            '-t', '5',                  # Duración del video en segundos
            '-pix_fmt', 'yuv420p',      # Formato de píxeles compatible
            '-y',                       # Sobrescribir archivo
            nombre_archivo
        ]
        subprocess.run(comando, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        # --- FIN DEL PLACEHOLDER ---
        rutas_videos.append(nombre_archivo)

    print("✅ Activos visuales generados (placeholders).")
    return rutas_videos

# --- Módulo 3: Ensamblaje y Postproducción ---
def ensamblar_video_final(lista_videos, archivo_salida="cortometraje_final.mp4"):
    """
    Une los clips de video usando FFmpeg.
    """
    print("\nMódulo 3: Ensamblando el cortometraje final...")

    with open("videos.txt", "w") as f:
        for video in lista_videos:
            f.write(f"file '{video}'\n")

    comando = [
        'ffmpeg', '-f', 'concat', '-safe', '0', '-i', 'videos.txt',
        '-c', 'copy', '-y', archivo_salida
    ]

    print(f"Ejecutando FFmpeg para crear: {archivo_salida}")
    subprocess.run(comando, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    print(f"✅ ¡Cortometraje final '{archivo_salida}' ensamblado con éxito!")

# --- Bloque de Ejecución Principal ---
if __name__ == "__main__":
    print("🎬 Iniciando el generador de cortometrajes con IA (MVP) 🎬")

    try:
        # 0. Configurar la API Key
        # Descomente la siguiente línea para la ejecución real
        # configurar_api()

        # 1. Leer el prompt inicial del archivo
        prompt_usuario = leer_prompt_de_archivo()

        # 2. Generar el guion
        # NOTA: Para probar el flujo sin una API Key, puede saltar la llamada a la API
        # y usar datos de guion de ejemplo.
        print("\n--- ADVERTENCIA ---")
        print("El siguiente paso requiere una API_KEY de Gemini válida.")
        print("Si no tiene una, el script fallará.")
        print("Puede modificar el código para usar datos de guion de ejemplo si es necesario.")
        print("---------------------\n")

        # Descomente la siguiente línea para la llamada real a la API
        # datos_guion = generar_guion_y_personajes(prompt_usuario)

        # Usamos datos de ejemplo para permitir que el script se ejecute sin API Key
        # Para una ejecución real, comente o elimine este bloque.
        datos_guion = {
            "personajes": [{"nombre": "Kael (Ejemplo)", "prompt_visual": ""}, {"nombre": "Lila (Ejemplo)", "prompt_visual": ""}],
            "escenas": [{"titulo": "Escena 1 (Ejemplo)", "prompt_video": ""}, {"titulo": "Escena 2 (Ejemplo)", "prompt_video": ""}]
        }
        print("Usando datos de guion de ejemplo para la demostración.")


        print("\n--- Datos del Guion ---")
        print(json.dumps(datos_guion, indent=2, ensure_ascii=False))
        print("-----------------------")

        # 3. Generar los activos visuales (placeholders)
        rutas_de_video_escenas = generar_activos_visuales(datos_guion)

        # 4. Ensamblar el video final
        ensamblar_video_final(rutas_de_video_escenas)

        print("\n🎉 Proceso completado. El archivo 'cortometraje_final.mp4' está listo. 🎉")

    except (ValueError, FileNotFoundError) as e:
        print(f"❌ Error de configuración o de archivo: {e}")
    except Exception as e:
        print(f"❌ Ocurrió un error inesperado durante la ejecución: {e}")
