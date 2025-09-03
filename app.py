from flask import Flask, render_template, request
import pickle
import numpy as np
import os
import gdown

app = Flask(__name__)

# Function to download pickle files from Google Drive
def download_from_drive(file_id, output):
    url = f"https://drive.google.com/uc?id={file_id}"
    if not os.path.exists(output):   # download only if not already downloaded
        gdown.download(url, output, quiet=False)

# Load data from Google Drive
def load_data():
    # Replace these IDs with your actual Google Drive file IDs
    files = {
        "popular": "1uvOaTL7rTo5Ol0pXboQ9y58246GDGZZM",
        "pt": "15FPLhGOWesmqMElN3shzsK8dP4Yvlj3E",
        "books": "1UOLPbOEMLsR-F_h-dUVulH414UcvSyjg",
        "similarity": "1R9VekeJg7515wHDzUmFS0ymN9cEt_k3j"
    }

    # Download files
    download_from_drive(files["popular"], "popular.pkl")
    download_from_drive(files["pt"], "pt.pkl")
    download_from_drive(files["books"], "book.pkl")
    download_from_drive(files["similarity"], "similarity_score.pkl")

    # Load pickle files
    return {
        'popular': pickle.load(open("popular.pkl", "rb")),
        'pt': pickle.load(open("pt.pkl", "rb")),
        'books': pickle.load(open("book.pkl", "rb")),
        'similarity': pickle.load(open("similarity_score.pkl", "rb"))
    }

# Load all data once at startup
data = load_data()

# Recommendation logic
def recommend(book_name):
    try:
        matches = [i for i, name in enumerate(data['pt'].index) 
                  if book_name.lower() in name.lower()]
        
        if not matches:
            return []
        
        index = matches[0]
        similar_items = sorted(enumerate(data['similarity'][index]), 
                             key=lambda x: x[1], reverse=True)[1:6]
        
        recommendations = []
        for i in similar_items:
            book_title = data['pt'].index[i[0]]
            book_data = data['books'][data['books']['Book-Title'] == book_title]
            if not book_data.empty:
                recommendations.append([
                    book_title,
                    book_data.iloc[0]['Book-Author'],
                    book_data.iloc[0]['Image-URL-M']
                ])
        
        return recommendations
    
    except Exception as e:
        print(f"Error in recommendation: {e}")
        return []

# Routes
@app.route('/')
def home():
    popular = data['popular']
    return render_template('index1.html',
                         book_name=list(popular['Book-Title'].values),
                         author=list(popular['Book-Author'].values),
                         image=list(popular['Image-URL-M'].values),
                         votes=list(popular['num_ratings'].values),
                         rating=list(popular['avg_ratings'].values))

@app.route('/recommend')
def recommend_ui():
    return render_template('recommend1.html')

@app.route('/recommend_books', methods=['POST'])
def recommend_books():
    user_input = request.form.get('user_input', '').strip()
    
    if not user_input:
        return render_template('recommend1.html', 
                            error_message="Please enter a book title")
    
    recommendations = recommend(user_input)
    
    if recommendations:
        return render_template('recommend1.html', 
                            data=recommendations,
                            searched_book=user_input)
    else:
        return render_template('recommend1.html',
                            error_message=f"No recommendations found for '{user_input}'")

@app.route('/contact')
def contact():
    return render_template('contact1.html')

if __name__ == '__main__':
    app.run(debug=True)
