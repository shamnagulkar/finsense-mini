
# 💰 FinSense — AI-Powered Personal Expense Analyzer

> Final Year Mini Project | ML Subject Submission

## 🎯 What It Does
- **Auto-categorizes** transactions using NLP + Logistic Regression (TF-IDF)
- **Visualizes** spending patterns with interactive charts
- **Detects** your spending personality using rule-based analysis
- **Nudges** you with personalized saving tips

## 🛠️ Tech Stack
| Layer | Tool |
|-------|------|
| ML Model | TF-IDF + Logistic Regression (Scikit-learn) |
| Frontend | Streamlit |
| Charts | Plotly |
| Data | Pandas |

## 🚀 Setup & Run

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Generate sample data
```bash
python generate_data.py
```

### Step 3 — Train the ML model
```bash
python train_model.py
```

### Step 4 — Launch the app
```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## 📁 File Structure
```
finsense_mini/
├── generate_data.py     # Generates synthetic transaction data
├── train_model.py       # Trains & evaluates the ML model
├── app.py               # Streamlit web app
├── requirements.txt     # Python dependencies
├── transactions.csv     # Generated after running generate_data.py
└── model.pkl            # Saved model after running train_model.py
```

## 🧠 ML Details
- **Algorithm:** Logistic Regression with TF-IDF vectorization
- **Features:** Transaction description text (unigrams + bigrams)
- **Categories:** Food & Dining, Transportation, Shopping, Entertainment, Education, Health, Bills & Utilities, Transfers & Finance
- **Expected Accuracy:** ~92-96%

## 📊 How to Use
1. Run all setup steps above
2. Open the app in browser
3. Click **"Use Demo Data"** to see it in action OR upload your own CSV
4. CSV format: `date, description, amount`

## 🔮 Future Scope (Final Year Project)
- Add persistent user accounts
- Bank statement PDF parsing
- Time series forecasting (Prophet)
- India-specific financial advisor (RAG + LLM)
- Behavioral nudge engine with RL
- Mobile app

## 👥 Team
Built as ML subject mini project — foundation for FinSense final year project.
