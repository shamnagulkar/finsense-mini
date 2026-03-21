import pandas as pd
import pickle
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.pipeline import Pipeline
import seaborn as sns

# ── 1. Load Data ──────────────────────────────────────────────────────────────
df = pd.read_csv("transactions.csv")
print(f"Dataset shape: {df.shape}")
print(f"Categories:\n{df['category'].value_counts()}\n")

# Only train on debit transactions — no point categorizing credits
if "type" in df.columns:
    df = df[df["type"] == "debit"]
    print(f"Training on {len(df)} debit transactions only")

X = df["description"]
y = df["category"]

# ── 2. Train/Test Split ───────────────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ── 3. Build Pipeline ─────────────────────────────────────────────────────────
pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),   # unigrams + bigrams
        max_features=5000,
        sublinear_tf=True
    )),
    ("clf", LogisticRegression(
        max_iter=1000,
        C=5.0,
        random_state=42
    ))
])

# ── 4. Train ──────────────────────────────────────────────────────────────────
pipeline.fit(X_train, y_train)

# ── 5. Evaluate ───────────────────────────────────────────────────────────────
y_pred = pipeline.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"✅ Accuracy: {acc * 100:.2f}%\n")
print(classification_report(y_test, y_pred))

# ── 6. Confusion Matrix ───────────────────────────────────────────────────────
cm = confusion_matrix(y_test, y_pred, labels=pipeline.classes_)
plt.figure(figsize=(10, 8))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=pipeline.classes_,
            yticklabels=pipeline.classes_)
plt.title(f"Confusion Matrix — Accuracy: {acc*100:.1f}%", fontsize=14)
plt.ylabel("Actual")
plt.xlabel("Predicted")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("confusion_matrix.png", dpi=150)
print("📊 Saved confusion_matrix.png")

# ── 7. Save Model ─────────────────────────────────────────────────────────────
with open("model.pkl", "wb") as f:
    pickle.dump(pipeline, f)
print("💾 Model saved as model.pkl")

# ── 8. Quick Prediction Test ──────────────────────────────────────────────────
test_cases = [
    "Zomato food order",
    "Uber cab ride",
    "Netflix monthly subscription",
    "Electricity bill payment",
    "Amazon shopping",
    "Gym membership fee"
]
print("\n🔍 Sample Predictions:")
for t in test_cases:
    pred = pipeline.predict([t])[0]
    print(f"  '{t}' → {pred}")