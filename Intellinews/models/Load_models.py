from transformers import pipeline, AutoTokenizer
from sentence_transformers import SentenceTransformer
print("Loading models...")
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
embedding_tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
embedding_model = SentenceTransformer("C:/models/all-MiniLM-L6-v2")
generator = pipeline("text2text-generation", model="C:/models/flan-t5-large", device=0)
classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
print("models loaded successfully...")