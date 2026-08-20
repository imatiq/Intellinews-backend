# from Intellinews.Utiles.Summerize import summarizer
from flask import request,jsonify
from transformers import pipeline

summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def summarize():
    text=request.args.get("text","").strip()
    if not text:
        return ""

    if len(text.split()) < 200:
        return jsonify(text)
    try:
        result = summarizer(
                text,
                max_length=200,
                min_length=50,
                do_sample=False
            )
        return jsonify(result)

    except Exception as e:
        print(f"   ⚠️ Summarization failed: {e}")
        return text   # fallback
