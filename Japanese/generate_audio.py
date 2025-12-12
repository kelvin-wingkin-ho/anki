import azure.cognitiveservices.speech as speechsdk
import pandas as pd
import os

# ----------------------------
# CONFIGURE HERE
# ----------------------------
AZURE_KEY = ""
AZURE_REGION = "eastus"
VOICE = "ja-JP-NanamiNeural"  # Change to Keita or Aoi if you want
INPUT_CSV = "flashcards.csv"
OUTPUT_CSV = "anki_output.csv"
AUDIO_DIR = "audio"
# ----------------------------

os.makedirs(AUDIO_DIR, exist_ok=True)

speech_config = speechsdk.SpeechConfig(subscription=AZURE_KEY, region=AZURE_REGION)
speech_config.speech_synthesis_voice_name = VOICE

df = pd.read_csv(INPUT_CSV)

audio_files = []

for idx, row in df.iterrows():
    japanese = row["japanese"]
    audio_path = f"{AUDIO_DIR}/card_{idx}.mp3"
    
    audio_config = speechsdk.audio.AudioOutputConfig(filename=audio_path)
    synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=audio_config)

    print(f"Generating audio for: {japanese}")
    synthesizer.speak_text_async(japanese).get()

    audio_files.append(audio_path)

df["audio"] = [f"[sound:{os.path.basename(a)}]" for a in audio_files]
df.to_csv(OUTPUT_CSV, index=False)

print("Done! Import anki_output.csv into Anki.")
