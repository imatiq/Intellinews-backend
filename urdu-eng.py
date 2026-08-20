from transformers import MarianMTModel, MarianTokenizer

model_name = "Helsinki-NLP/opus-mt-en-ur"
tokenizer = MarianTokenizer.from_pretrained(model_name, force_download=True)
model = MarianMTModel.from_pretrained(model_name, force_download=True)


while True:
    text = input("Enter Text: ")
    batch = tokenizer([text], return_tensors="pt", padding=True, truncation=True)
    translated = model.generate(**batch)
    print(tokenizer.decode(translated[0], skip_special_tokens=True))
