from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# Training sample vendors
vendors = [
    "Amazon",
    "Staples",
    "FedEx",
    "HD Supply"
]

labels = [
    "amazon",
    "staples",
    "fedex",
    "hd_supply"
]

# Train simple model
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(vendors)

model = LogisticRegression()
model.fit(X, labels)


def detect_vendor(text):
    """
    Detect vendor name from invoice text
    """

    vec = vectorizer.transform([text])

    prediction = model.predict(vec)

    return prediction[0]