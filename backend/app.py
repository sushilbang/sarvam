import os
import base64
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from sarvamai import SarvamAI, TooManyRequestsError
from sarvamai.core.api_error import ApiError

load_dotenv()

app = Flask(__name__)
CORS(app) # allows chrome extension to make requests to localhost

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s in %(module)s]: %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("server.log")
    ]
)

logger = logging.getLogger(__name__)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saved_audios")
os.makedirs(OUTPUT_DIR, exist_ok=True)

SARVAM_API_KEY=os.environ.get("SARVAM_API_KEY")
client = SarvamAI(api_subscription_key=SARVAM_API_KEY)

@app.route('/process-text', methods=['POST'])
def process_text():
    data = request.json or {}
    raw_text = data.get('text', '')

    if not raw_text:
        logger.warning("Received an empty text translation request.")
        return jsonify({"error": "No text provided"}), 400
    
    char_count=len(raw_text)
    truncated_text=raw_text[:1000]
    logger.info(f"Processing new request. Original text length: {char_count} chars. Truncating to 1000 chars.")

    try:
        logger.info("Initiating Sarvam translation request (en-IN -> hi-IN)...")
        translate_response = client.text.translate(
            input=truncated_text,
            source_language_code="en-IN",
            target_language_code="hi-IN",
            mode="classic-colloquial",
            speaker_gender="Female"
        )
        hindi_text=translate_response.translated_text
        logger.info("Translation successfully completed.")
    except TooManyRequestsError:
        logger.error("Translation failed: Hit Sarvam API Rate limits (429).")
        return jsonify({"error": "Rate limit reached. Please try again later."}), 429
    except ApiError as e:
        logger.error(f"Sarvam Translation API error [{e.status_code}]: {e.body}")
        return jsonify({"error": f"Sarvam Translation API returned error status {e.status_code}"}), 500
    except Exception as e:
        logger.exception("Unexpected exception occurred during translation parsing.")
        return jsonify({"error": "Internal translation processor error."}), 500
    
    if not hindi_text:
        return jsonify({"error": f"Translation resulted in empty text"}), 500

    try:
        tts_response = client.text_to_speech.convert(
            text=hindi_text,
            target_language_code="hi-IN",
            model="bulbul:v3",
            speaker="shreya"
        )
        audio_base64=tts_response.audios[0] if tts_response.audios else None
        
        saved_file_path = None
        if audio_base64:
            logger.info("Audio generation completed successfully. Saving file locally...")
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"translation_{timestamp}.wav"
            full_path = os.path.join(OUTPUT_DIR, filename)
            
            audio_bytes = base64.b64decode(audio_base64)
            with open(full_path, "wb") as audio_file:
                audio_file.write(audio_bytes)
                
            saved_file_path = full_path
            logger.info(f"Audio safely stored on your machine at: {full_path}")
        else:
            logger.warning("TTS API reported success, but the audio array returned was empty.")
            
        return jsonify({
            "translated_text": hindi_text,
            "audio": audio_base64,
            "saved_locally": saved_file_path is not None,
            "file_path": saved_file_path
        })
    except TooManyRequestsError:
        logger.error("TTS conversion failed: Hit Sarvam API Rate limits (429).")
        return jsonify({"error": "Rate limit reached during speech generation.", "translated_text": hindi_text}), 429
    except ApiError as e:
        logger.error(f"Sarvam TTS API error [{e.status_code}]: {e.body}")
        return jsonify({"error": f"Sarvam TTS API returned error status {e.status_code}", "translated_text": hindi_text}), 500
    except Exception as e:
        logger.exception("Unexpected exception occurred during Text-to-Speech conversion.")
        return jsonify({"error": "Internal speech synthesis processor error.", "translated_text": hindi_text}), 500
    
if __name__ == "__main__":
    logger.info(f"Audio file storage directory ready at: {OUTPUT_DIR}")
    app.run(port=5000, debug=True)