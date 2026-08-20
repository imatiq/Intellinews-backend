from newspaper import Article
url = "https://tribune.com.pk/story/2585100/adil-raja-six-others-handed-to-double-life-sentences-for-digital-terrorism"
article = Article(url)
article.download()
article.parse()
print("Title:", article.title)
print("\nArticle Text:\n")
print(article.text)
print("\nAuther\n", article.authors)
print("\npublished Date\n",article.publish_date)
print("\nSource\n",article.url)

