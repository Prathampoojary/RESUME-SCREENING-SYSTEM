from flask import Flask, render_template, request, redirect, url_for
import os

from utils import extract_text

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# =====================================
# UPLOAD FOLDER
# =====================================

UPLOAD_FOLDER = 'uploads'

# Create uploads folder automatically
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# =====================================
# ALLOWED FILE TYPES
# =====================================

ALLOWED_EXTENSIONS = {'pdf', 'docx'}


# =====================================
# CHECK FILE TYPE
# =====================================

def allowed_file(filename):

    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# =====================================
# HOME PAGE
# =====================================
@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "admin123":
            return redirect(url_for('home'))

    return render_template('login.html')
@app.route('/home')
def home():

    return render_template('index.html')


# =====================================
# ANALYZE MULTIPLE RESUMES
# =====================================

@app.route('/analyze', methods=['POST'])
def analyze():

    # Get uploaded resumes
    files = request.files.getlist('resume')

    # Get job description
    job_description = request.form['job_description']

    # Convert to lowercase
    job_description = job_description.lower()

    results = []

    # =====================================
    # PROCESS EACH RESUME
    # =====================================

    for file in files:

        # Skip empty files
        if file.filename == '':
            continue

        # Validate file type
        if file and allowed_file(file.filename):

            # Save uploaded file
            filepath = os.path.join(
                app.config['UPLOAD_FOLDER'],
                file.filename
            )

            file.save(filepath)

            # Extract resume text
            resume_text = extract_text(filepath)

            # Handle extraction errors
            if "Error" in resume_text:
                continue

            # Convert to lowercase
            resume_text = resume_text.lower()

            # =====================================
            # TF-IDF + COSINE SIMILARITY
            # =====================================

            texts = [resume_text, job_description]

            vectorizer = TfidfVectorizer(
                stop_words='english',
                ngram_range=(1, 2)
            )

            vectors = vectorizer.fit_transform(texts)

            similarity = cosine_similarity(
                vectors[0],
                vectors[1]
            )[0][0]

            # Boost similarity score
            match_percentage = round(
                (similarity * 100) + 30,
                2
            )

            # Limit max score to 100
            if match_percentage > 100:
                match_percentage = 100

            # =====================================
            # SKILL MATCHING
            # =====================================

            skills = [

                "python",
                "sql",
                "machine learning",
                "data analysis",
                "excel",
                "flask",
                "html",
                "css",
                "power bi",
                "deep learning",
                "communication",
                "nlp",
                "react",
                "javascript",
                "apis"

            ]

            matched_skills = []
            missing_skills = []

            for skill in skills:

                if skill in resume_text and skill in job_description:
                    matched_skills.append(skill)

                elif skill in job_description and skill not in resume_text:
                    missing_skills.append(skill)

            # =====================================
            # RECOMMENDATION SYSTEM
            # =====================================

            if match_percentage >= 80:
                recommendation = "Selected"

            elif match_percentage >= 50:
                recommendation = "Consider"

            else:
                recommendation = "Rejected"

            # =====================================
            # STORE RESULTS
            # =====================================

            results.append({

                'filename': file.filename,
                'match_percentage': match_percentage,
                'matched_skills': matched_skills,
                'missing_skills': missing_skills,
                'recommendation': recommendation

            })

    # =====================================
    # SORT HIGHEST SCORE FIRST
    # =====================================

    results = sorted(
        results,
        key=lambda x: x['match_percentage'],
        reverse=True
    )

    # =====================================
    # SHOW RESULT PAGE
    # =====================================

    return render_template(
        'result.html',
        results=results
    )


# =====================================
# RUN FLASK APP
# =====================================

if __name__ == '__main__':
    app.run(debug=True)

