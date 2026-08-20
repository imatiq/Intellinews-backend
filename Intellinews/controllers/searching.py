# import os
# import re
# import pickle
# import faiss
# import numpy as np
# from tqdm import tqdm
# from difflib import SequenceMatcher
# from datetime import datetime, timedelta
#
# from flask import request, jsonify
# from sentence_transformers import SentenceTransformer
# from transformers import pipeline, AutoTokenizer
#
# from Intellinews.Config.db_config import create_connection
# from Intellinews.Scrapping.Components.NewsClassification import get_category
# from Intellinews.Utiles.Extract_dates import extract_dates
#
#
# # ===============================
# # CONFIG
# # ===============================
# FAISS_INDEX_FILE = "C:/Users/Admin/PycharmProjects/FinalYearProject/Intellinews/controllers/faiss_index.bin"
# EMBED_METADATA_FILE = "C:/Users/Admin/PycharmProjects/FinalYearProject/Intellinews/controllers/embeddings_meta.pkl"
# LAST_ID_FILE = "C:/Users/Admin/PycharmProjects/FinalYearProject/Intellinews/controllers/last_indexed_id.txt"
#
# DEFAULT_RECENT_DAYS = 2 # 🔥 key fix
#
# # ===============================
# # MODELS
# # ===============================
# embedding_model = SentenceTransformer("C:/models/all-MiniLM-L6-v2")
# generator = pipeline(
#     "text2text-generation",
#     model="C:/models/flan-t5-large",
#     device=0
# )
# tokenizer = AutoTokenizer.from_pretrained("C:/models/flan-t5-large")
#
# # ===============================
# # DATABASE
# # ===============================
# conn = create_connection()
# cursor = conn.cursor()
#
#
# # ===============================
# # LOAD LAST INDEXED ID
# # ===============================
# try:
#     with open(LAST_ID_FILE, "r") as f:
#         last_indexed_id = int(f.read().strip())
# except FileNotFoundError:
#     last_indexed_id = 0
#
#
# # ===============================
# # LOAD ARTICLES FROM DB
# # ===============================
# def load_articles(last_id=0):
#     query = f"""
#     SELECT n.Nid, n.Title, n.Source, n.Date, n.Language,
#            n.Content, n.Summary, c.Cname
#     FROM News n
#     JOIN NewsCategory nc ON n.Nid = nc.Nid
#     JOIN Category c ON nc.Cid = c.Cid
#     WHERE n.Nid > {last_id}
#     ORDER BY n.Date DESC
#     """
#     cursor.execute(query)
#
#     articles = []
#     for r in cursor.fetchall():
#         articles.append({
#             "id": r.Nid,
#             "title": r.Title,
#             "source": r.Source,
#             "date": r.Date,
#             "language": r.Language,
#             "content": r.Content,
#             "summary": r.Summary,
#             "category": r.Cname
#         })
#     return articles
#
#
# # ===============================
# # LOAD / INIT FAISS
# # ===============================
# if os.path.exists(FAISS_INDEX_FILE) and os.path.exists(EMBED_METADATA_FILE):
#     index = faiss.read_index(FAISS_INDEX_FILE)
#     with open(EMBED_METADATA_FILE, "rb") as f:
#         all_articles = pickle.load(f)
# else:
#     index = None
#     all_articles = []
#
#
# # ===============================
# # UPDATE FAISS INDEX
# # ===============================
# new_articles = load_articles(last_indexed_id)
#
# if new_articles:
#     print(f"Indexing {len(new_articles)} new articles...")
#
#     contents = [a["content"] for a in new_articles]
#     embeddings = []
#
#     for text in tqdm(contents, desc="Encoding"):
#         emb = embedding_model.encode(text, convert_to_numpy=True)
#         embeddings.append(emb)
#
#     embeddings = np.array(embeddings)
#
#     if index is None:
#         index = faiss.IndexFlatL2(embeddings.shape[1])
#
#     index.add(embeddings)
#     all_articles.extend(new_articles)
#
#     faiss.write_index(index, FAISS_INDEX_FILE)
#     with open(EMBED_METADATA_FILE, "wb") as f:
#         pickle.dump(all_articles, f)
#
#     last_indexed_id = max(a["id"] for a in new_articles)
#     with open(LAST_ID_FILE, "w") as f:
#         f.write(str(last_indexed_id))
#
#
# # ===============================
# # SEMANTIC SEARCH (FIXED)
# # ===============================
# def retrieve_top_k(query_text, category=None,
#                    start_date=None, end_date=None,
#                    single_date=None, top_k=3):
#
#     filtered_indices = []
#
#     # 🔥 DEFAULT RECENT FILTER
#     if not single_date and not start_date and not end_date:
#         today = datetime.now().date()
#         start_date = today - timedelta(days=DEFAULT_RECENT_DAYS)
#
#     for i, article in enumerate(all_articles):
#         art_date = article["date"]
#         art_cat = article["category"]
#
#         if category and art_cat != category:
#             continue
#
#         if single_date:
#             if art_date != single_date:
#                 continue
#         elif start_date and end_date:
#             if not (start_date <= art_date <= end_date):
#                 continue
#         elif start_date:
#             if art_date < start_date:
#                 continue
#
#         filtered_indices.append(i)
#
#     if not filtered_indices:
#         return []
#
#     subset_embeddings = np.array([index.reconstruct(i) for i in filtered_indices])
#     temp_index = faiss.IndexFlatL2(subset_embeddings.shape[1])
#     temp_index.add(subset_embeddings)
#
#     query_emb = embedding_model.encode(query_text, convert_to_numpy=True)
#     _, I = temp_index.search(np.array([query_emb]), top_k)
#
#     return [all_articles[filtered_indices[i]] for i in I[0]]
#
#
# # ===============================
# # CONTEXT BUILDER
# # ===============================
# def build_context(articles, max_tokens=512):
#     text = "\n".join(a["content"] for a in articles)
#     encoded = tokenizer(text, truncation=True, max_length=max_tokens, return_tensors="pt")
#     return tokenizer.decode(encoded["input_ids"][0], skip_special_tokens=True)
#
#
# # ===============================
# # ANSWER GENERATION
# # ===============================
# def generate_answer(query, articles):
#     context = build_context(articles)
#     prompt = f"""
# Answer the question based on the news below.
#
# News:
# {context}
#
# Question:
# {query}
# """
#
#     outputs = generator(
#         prompt,
#         max_new_tokens=300,
#         do_sample=True,
#         temperature=0.4,
#         num_return_sequences=2
#     )
#
#     def score(a):
#         return SequenceMatcher(None, query, a["generated_text"]).ratio()
#
#     best = max(outputs, key=score)
#     return best["generated_text"].strip()
#
#
# # ===============================
# # SUMMARY (NON-LLM)
# # ===============================
# def simple_summary(article):
#     text = article.get("summary") or article.get("content") or ""
#     sentences = re.split(r'(?<=[.!?])\s+', text)
#     return " ".join(sentences[:3]).strip()
#
#
# # ===============================
# # API ENTRY POINT
# # ===============================
# def semantic_search():
#     user_query = request.args.get("query", "").strip()
#     useLLM = request.args.get("useLLM", "false").lower() == "true"
#
#     if not user_query:
#         return jsonify({"error": "Query required"}), 400
#
#     # ---- Dates ----
#     dates = extract_dates(user_query) or {}
#     single_date = start_date = end_date = None
#
#     if "date" in dates:
#         single_date = datetime.strptime(dates["date"], "%Y-%m-%d").date()
#     else:
#         if dates.get("from"):
#             start_date = datetime.strptime(dates["from"], "%Y-%m-%d").date()
#         if dates.get("to"):
#             end_date = datetime.strptime(dates["to"], "%Y-%m-%d").date()
#
#     # ---- Category ----
#     try:
#         cat = get_category(user_query)
#         category = None if cat[0] == "Uncategorized" else cat[0]
#     except:
#         category = None
#
#     articles = retrieve_top_k(
#         query_text=user_query,
#         category=category,
#         start_date=start_date,
#         end_date=end_date,
#         single_date=single_date
#     )
#
#     if not articles:
#         return jsonify({"message": "No relevant recent news found."})
#
#     if useLLM:
#         return jsonify({
#             "query": user_query,
#             "category": category,
#             "answer": generate_answer(user_query, articles),
#             "articles": articles
#         })
#
#     return jsonify({
#         "answer": simple_summary(articles[0]),
#         "articles": articles
#     })
