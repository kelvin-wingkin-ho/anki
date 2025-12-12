import azure.cognitiveservices.speech as speechsdk
import genanki
import pandas as pd
import os

# ----------------------------
# CONFIGURATION
# ----------------------------
AZURE_KEY = ""
AZURE_REGION = "eastus"
VOICE = "ja-JP-NanamiNeural"  # Change to Keita/Aoi if preferred

INPUT_CSV = "flashcards.csv"  # CSV with columns: english,japanese
OUTPUT_APKG = "japanese_deck.apkg"
AUDIO_DIR = "audio"
# ----------------------------

# Create audio folder if needed
os.makedirs(AUDIO_DIR, exist_ok=True)

# Configure Azure TTS
speech_config = speechsdk.SpeechConfig(subscription=AZURE_KEY, region=AZURE_REGION)
speech_config.speech_synthesis_voice_name = VOICE

# Read CSV
df = pd.read_csv(INPUT_CSV)

# Prepare Anki deck
model = genanki.Model(
    1607392319,
    'Japanese Audio Model',
    fields=[{'name': 'Front'}, {'name': 'Back'}],
    templates=[{
        'name': 'Card 1',
        'qfmt': '{{Front}}',
        'afmt': '{{Front}}<hr id="answer">{{Back}}',
    }]
)

deck = genanki.Deck(2059400110, 'Japanese Flashcards with Audio')

media_files = []

# Generate audio and add notes
for idx, row in df.iterrows():
    english = row["english"]
    japanese = row["japanese"]
    audio_file = f"{AUDIO_DIR}/card_{idx}.mp3"

    # Generate audio using Azure TTS
    audio_config = speechsdk.audio.AudioOutputConfig(filename=audio_file)
    synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=audio_config)
    print(f"Generating audio for: {japanese}")
    synthesizer.speak_text_async(japanese).get()

    media_files.append(audio_file)

    # Create Anki note
    back_content = f"{japanese} <br>[sound:{os.path.basename(audio_file)}]"
    note = genanki.Note(model=model, fields=[english, back_content])
    deck.add_note(note)

# Build APKG
genanki.Package(deck, media_files=media_files).write_to_file(OUTPUT_APKG)
print(f"✅ Deck created: {OUTPUT_APKG}")
