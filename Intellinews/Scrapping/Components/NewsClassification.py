from Intellinews.models.Load_models import classifier
from Intellinews.Utiles.Candidate_Labels import candidate_labels
def classify(title: str, threshold: float = 0.60):
    try:
        text_to_classify = f"{title}"

        Candidate_Labels,row=candidate_labels()

        # Run zero-shot classification
        result = classifier(text_to_classify, Candidate_Labels, multi_label=True)

        # Filter labels above threshold
        selected_labels = [
            label for label, score in zip(result['labels'], result['scores']) if score >= threshold
        ]
        selected_scores = [
            f"{score:.2f}" for score in result['scores'] if score >= threshold
        ]

        predicted_category = ", ".join(selected_labels) if selected_labels else "Uncategorized"
        confidence = ", ".join(selected_scores)

        predicted_list = [p.strip() for p in predicted_category.split(",")]

        # Extract matching Cids
        matched_cids = [item['Cid'] for item in row if item['Cname'] in predicted_list]


        if predicted_category!="Uncategorized":
            return matched_cids
            print("Predicted category",predicted_category," Cids: ",matched_cids)

    except Exception as e:
        print(f"❌ Error classifying or saving: {e}")


def get_category(title: str, threshold: float = 0.7):
    try:
        # Text to classify
        text_to_classify = title

        # Get candidate labels
        Candidate_Labels, row = candidate_labels()

        # Zero-shot classification
        result = classifier(text_to_classify, Candidate_Labels, multi_label=False)

        # Filter labels above threshold
        selected_labels = [
            label for label, score in zip(result['labels'], result['scores']) if score >= threshold
        ]

        # If no label meets threshold, assign "Uncategorized"
        predicted_list = [p.strip() for p in selected_labels] if selected_labels else ["Uncategorized"]

        # Return category name(s)
        return predicted_list

    except Exception as e:
        print(f"❌ Error classifying: {e}")
        return ["Uncategorized"]



