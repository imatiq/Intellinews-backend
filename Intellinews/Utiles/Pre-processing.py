import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# Make sure required NLTK resources are downloaded (run once)
# nltk.download('stopwords')
# nltk.download('wordnet')

# Load dataset
df = pd.read_excel('NewsDataset.xlsx', engine='openpyxl')

# Remove missing values
df.dropna(subset=['Title', 'Content'], inplace=True)

# Remove duplicate rows based on both Title & Content
df.drop_duplicates(subset=['Content'], keep='first', inplace=True)
df.drop_duplicates(subset=['Title'], keep='first', inplace=True)

# Initialize tools
stop_words = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

def clean_text(text):
    # Lowercase
    text = text.lower()
    # Remove HTML tags
    text = re.sub(r'<.*?>', '', text)
    # Keep only letters, numbers, and spaces
    text = re.sub(r'[^a-z0-9\s]', '', text)
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text).strip()
    # Tokenize + remove stopwords + lemmatize
    words = [lemmatizer.lemmatize(w) for w in text.split() if w not in stop_words]
    return " ".join(words)

def word_count(text):
    return len(str(text).split())

# 🔹 Filter: Keep only English titles & content
english_pattern = r'^[a-zA-Z0-9\s.,!?\'"-]+$'
df = df[df['Title'].str.match(english_pattern, na=False)]
df = df[df['Content'].str.match(english_pattern, na=False)]

# Reset index
df.reset_index(drop=True, inplace=True)

# Apply cleaning
df['clean_title'] = df['Title'].apply(clean_text)
df['clean_content'] = df['Content'].apply(clean_text)

# Final cleaned dataset
cleaned_df = df[['Published Date', 'clean_title', 'clean_content']]

# Save to CSV
cleaned_df.to_csv('CleanedNewsDataset1.csv', index=False, encoding='utf-8')

print("✅ Cleaned dataset saved as CleanedNewsDataset1.csv")
print(cleaned_df.head())
