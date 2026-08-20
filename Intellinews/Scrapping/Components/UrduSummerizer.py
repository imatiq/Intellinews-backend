# from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
# import torch
#
# # Load Urdu summarization model
# MODEL_NAME = "C:/models/bart_urdu_model"
# print("Loading model...")
# tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
# model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
#
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
# model = model.to(device)
# print("Model loaded successfully!\n")
#
# # Example Urdu article
# article = """
# آج اسلام آباد میں اہم اجلاس ہوا اور حکومت نے مختلف شعبوں میں اہم فیصلے کیے۔
# اس اجلاس میں وزیر اعظم، وزراء اور دیگر حکومتی اہلکاروں نے شرکت کی۔
# اہم فیصلوں میں تعلیم، صحت اور انفراسٹرکچر کی ترقی شامل ہے۔
# """
#
# # Tokenize input
# inputs = tokenizer(article, return_tensors="pt", truncation=True, padding=True, max_length=512)
# inputs = {key: val.to(device) for key, val in inputs.items()}
#
# # Generate summary
# summary_ids = model.generate(inputs["input_ids"], max_length=100, num_beams=4, early_stopping=True)
# summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
#
# print("Original Article:\n", article)
# print("\nGenerated Summary:\n", summary)
#
#
