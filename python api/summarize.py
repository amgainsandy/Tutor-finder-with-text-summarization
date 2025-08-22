from flask import Flask, request, jsonify
from flask_cors import CORS
import math
import spacy
from nltk.stem import WordNetLemmatizer
from collections import defaultdict

# Initialize Flask app and CORS
app = Flask(__name__)
CORS(app)

# Load NLP tools
nlp = spacy.load("en_core_web_sm")
lemmatizer = WordNetLemmatizer()

# Text summarization function with word importance tracking
def summarize_text_with_word_importance(text):
    doc = nlp(text)
    sentences = list(doc.sents)
    total_sentences = len(sentences)

    stopwords = nlp.Defaults.stop_words
    freq_matrix = {}
    sentence_strings = [sent.text.strip() for sent in sentences]

    for sent in sentence_strings:
        words = [lemmatizer.lemmatize(word.lower()) for word in sent.split() if word.isalnum()]
        freq_table = {word: words.count(word) for word in words if word not in stopwords}
        freq_matrix[sent] = freq_table

    tf_matrix = {
        sent: {word: count / len(freq_table) for word, count in freq_table.items()}
        for sent, freq_table in freq_matrix.items()
    }

    sent_per_word = defaultdict(int)
    for freq_table in freq_matrix.values():
        for word in freq_table:
            sent_per_word[word] += 1

    idf_matrix = {
        sent: {
            word: math.log10(total_sentences / (1 + sent_per_word[word]))
            for word in freq_table
        }
        for sent, freq_table in freq_matrix.items()
    }

    tf_idf_matrix = {
        sent: {
            word: tf_matrix[sent][word] * idf_matrix[sent][word]
            for word in tf_matrix[sent]
        }
        for sent in tf_matrix
    }

    sentence_scores = {
        sent: sum(tf_idf_matrix[sent].values()) / (len(tf_idf_matrix[sent]) or 1)
        for sent in tf_idf_matrix
    }

    # Pick top 2 sentences with highest scores
    # old code
    # top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)[:2]
    # new code
    # Dynamically pick top N sentences based on text length (30% of total)
    num_sentences = max(2, round(total_sentences * 0.3))
    top_sentences = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)[:num_sentences]

    summary_sentences = [sent for sent, score in top_sentences]
    summary = " ".join(summary_sentences)

    # Word importance based on selected sentences
    word_importance = defaultdict(float)
    for sent in summary_sentences:
        for word, score in tf_idf_matrix[sent].items():
            word_importance[word] += score

    max_score = max(word_importance.values()) if word_importance else 1
    word_importance = {word: score / max_score for word, score in word_importance.items()}

    return summary, len(text.split()), len(summary.split()), word_importance


# Endpoint for summarization with word importance
@app.route("/summarize", methods=["POST"])
def summarize():
    data = request.get_json()

    input_type = data.get("input_type")
    text = data.get("text", "").strip()

    if input_type != "1" or not text:
        return jsonify({"error": "Invalid or missing text input."}), 400

    summary, original_word_count, summary_word_count, word_importance = summarize_text_with_word_importance(text)

    # Sort words by importance for the response
    sorted_words = sorted(word_importance.items(), key=lambda x: x[1], reverse=True)
    
    return jsonify({
        "summary": summary,
        "word_importance": [{"word": word, "score": round(score, 4)} for word, score in sorted_words],
        "original_word_count": original_word_count,
        "summary_word_count": summary_word_count
    })

# Run the app
if __name__ == "__main__":
    app.run(debug=True)