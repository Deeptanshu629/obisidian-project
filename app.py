from flask import Flask, render_template, request, jsonify
from googletrans import Translator
from gtts import gTTS
import json
import os
import random
import re

app = Flask(__name__)
translator = Translator()

# -----------------------------
# Load JSON dictionaries
# -----------------------------
with open("garhwali.json", encoding="utf-8") as f:
    garhwali_dict = json.load(f)

with open("kumaoni.json", encoding="utf-8") as f:
    kumaoni_dict = json.load(f)

with open("jaunsari.json", encoding="utf-8") as f:
    jaunsari_dict = json.load(f)

# -----------------------------
# Correction file setup
# -----------------------------
CORRECTION_FILE = "corrections.json"

if not os.path.exists(CORRECTION_FILE):
    with open(CORRECTION_FILE, "w") as f:
        json.dump([], f)
def fast_translate(text):

    text = text.lower()

    # FULL SENTENCE (HIGH ACCURACY)
    if "hello how are you" in text:
        return "जै बद्रीविशाल, तु कैस छा"

    if "how are you" in text:
        return "तु कैस छा"

    if "hello" in text:
        return "जै बद्रीविशाल"

    if "what are you doing" in text:
        return "तु क्य करदा छा"

    if "where are you going" in text:
        return "तु कां जांदा छा"

    return None
# -----------------------------
# Convert function
# -----------------------------
def convert(text, dictionary):

    import re

    text = text.lower()
    words = re.findall(r'\w+', text)

    print("WORDS:", words)   # ✅ अब सही जगह

    result = []

    for w in words:
        if w in dictionary:
            print("MATCH:", w, "->", dictionary[w])
            result.append(dictionary[w])
        else:
            result.append(w)

    return " ".join(result)

# -----------------------------
# Phrase Fix (IMPORTANT)
# -----------------------------
def smart_replace(text):

    text = text.lower()

    text = text.replace("कैसे हो", "कैस छा")
    text = text.replace("कैसे हो तुम", "तु कैस छा")
    text = text.replace("आप कैसे हो", "तु कैस छा")
    text = text.replace("कैसे हैं", "कैस छा")

    return text

# -----------------------------
# Tone function
# -----------------------------
def add_garhwali_tone(text):
    tones = ["ओ भुला", "अरे सुन", "ओ भाई", ""]
    prefix = random.choice(tones)

    if prefix:
        return prefix + ", " + text
    else:
        return text

# -----------------------------
# Main route
# -----------------------------
@app.route("/", methods=["GET", "POST"])
def index():

    output = ""

    if request.method == "POST":

        text = request.form.get("text", "")
        lang = request.form["lang"]
        use_tone = request.form.get("tone")

        try:
            hindi = translator.translate(text, src="auto", dest="hi").text
        except:
            hindi = text

        # -------- Language logic --------
        if lang == "garhwali":

            hindi = smart_replace(hindi)   # 👈 IMPORTANT

            output = convert(hindi, garhwali_dict)

            if use_tone == "on":
                output = add_garhwali_tone(output)

        elif lang == "kumaoni":
            output = convert(hindi, kumaoni_dict)

        elif lang == "jaunsari":
            output = convert(hindi, jaunsari_dict)

        else:
            output = hindi

        # -------- TTS --------
        if output.strip():
            tts = gTTS(output, lang="hi", slow=True)
            tts.save("static/output.mp3")

    return render_template("index.html", output=output)

# -----------------------------
# Suggest correction
# -----------------------------
@app.route("/suggest", methods=["POST"])
def suggest():

    wrong = request.form["wrong"]
    correct = request.form["correct"]

    with open(CORRECTION_FILE, "r") as f:
        data = json.load(f)

    data.append({
        "wrong": wrong,
        "correct": correct
    })

    with open(CORRECTION_FILE, "w") as f:
        json.dump(data, f, indent=2)

    return "Suggestion submitted"

# -----------------------------
# API route
# -----------------------------
@app.route("/api/translate", methods=["POST"])
def api_translate():

    data = request.json
    text = data.get("text", "")
    lang = data.get("language", "hindi")

    try:
        detected = translator.detect(text).lang
        translated = translator.translate(text, src=detected, dest="hi").text
    except:
        translated = text

    if lang == "garhwali":
        translated = smart_replace(translated)
        output = convert(translated, garhwali_dict)

    elif lang == "kumaoni":
        output = convert(translated, kumaoni_dict)

    elif lang == "jaunsari":
        output = convert(translated, jaunsari_dict)

    else:
        output = translated

    return jsonify({
        "translation": output
    })

# -----------------------------
# Run
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)