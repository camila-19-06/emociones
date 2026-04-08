from flask import Flask, render_template, Response, jsonify
import cv2
import threading
import time
from deepface import DeepFace
import numpy as np

app = Flask(__name__)

# --- Configuración de Datos Globales ---
current_data = {
    "emotion": "Esperando...",
    "age": "0",
    "gender": "Esperando..."
}

# Traducciones
TRAD_EMO = {
    'angry': 'Enojado 😠', 'disgust': 'Asco 🤮', 'fear': 'Miedo 😨',
    'happy': 'Feliz 😊', 'sad': 'Triste 😢', 'surprise': 'Sorprendido 😲',
    'neutral': 'Neutral 😐'
}
TRAD_GEN = {'Man': 'Hombre 👨', 'Woman': 'Mujer 👩'}

# --- Lógica de IA ---
def analyze_frame(frame):
    global current_data
    try:
        # Análisis ligero
        res = DeepFace.analyze(
            frame, 
            actions=['emotion', 'age', 'gender'],
            enforce_detection=False,
            detector_backend='opencv',
            silent=True
        )
        if isinstance(res, list): res = res[0]
        
        emo_raw = res['dominant_emotion']
        current_data["emotion"] = TRAD_EMO.get(emo_raw, emo_raw.capitalize())
        current_data["age"] = str(int(res['age']))
        gen_raw = res['dominant_gender']
        current_data["gender"] = TRAD_GEN.get(gen_raw, gen_raw)
    except Exception as e:
        print(f"Error en IA: {e}")

# --- Generador de Video (MJPEG) ---
def gen_frames():
    cap = cv2.VideoCapture(0)
    frame_count = 0
    
    while True:
        success, frame = cap.read()
        if not success:
            break
        else:
            frame = cv2.flip(frame, 1)
            frame_count += 1
            
            # Analizar cada 30-45 frames (~1-2 seg)
            if frame_count % 45 == 0:
                # Lanzar en hilo para no trabar el stream
                threading.Thread(target=analyze_frame, args=(frame.copy(),), daemon=True).start()
            
            # Codificar para streaming
            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# --- Rutas Flask ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/data')
def get_data():
    return jsonify(current_data)

if __name__ == '__main__':
    # Warm up de modelos
    print("🚀 Inicializando modelos de DeepFace...")
    dummy = np.zeros((480, 640, 3), dtype=np.uint8)
    try:
        DeepFace.analyze(dummy, actions=['emotion'], enforce_detection=False, silent=True)
        print("✅ Modelos cargados.")
    except:
        print("⚠️ Error cargando modelos, se cargarán al primer frame.")
        
    app.run(debug=False, port=5000, host='0.0.0.0')
