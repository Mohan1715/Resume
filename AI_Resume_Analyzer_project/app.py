import os
import json
from datetime import datetime
from flask import Flask, render_template, url_for, flash, redirect, request, send_from_directory, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, current_user, logout_user, login_required
from werkzeug.utils import secure_filename
from config import Config

# Document processing libraries
import PyPDF2
from docx import Document

# NLP Libraries
import spacy
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from collections import Counter
import re

# Ensure NLTK data is downloaded
try:
    nltk.data.find('corpora/stopwords')
    nltk.data.find('corpora/wordnet')
except nltk.downloader.DownloadError:
    nltk.download('stopwords')
    nltk.download('wordnet')
    nltk.download('omw-1.4')

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Downloading spaCy model 'en_core_web_sm'...")
    os.system('python -m spacy download en_core_web_sm')
    nlp = spacy.load("en_core_web_sm")


app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# Ensure upload folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

from models import User, Resume # Import models after db and login_manager are initialized

@app.before_first_request
def create_tables():
    db.create_all()

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def extract_text_from_pdf(pdf_path):
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ''
            for page in reader.pages:
                text += page.extract_text() or ''
            return text
    except Exception as e:
        app.logger.error(f"Error extracting text from PDF {pdf_path}: {e}")
        return None

def extract_text_from_docx(docx_path):
    try:
        document = Document(docx_path)
        text = ''
        for paragraph in document.paragraphs:
            text += paragraph.text + '\n'
        return text
    except Exception as e:
        app.logger.error(f"Error extracting text from DOCX {docx_path}: {e}")
        return None

def preprocess_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text) # Remove special characters
    doc = nlp(text)
    tokens = [token.lemma_ for token in doc if not token.is_stop and not token.is_punct and token.text.strip()]
    return " ".join(tokens)

# Helper for skill matching (can be expanded with a more comprehensive list)
def get_common_skills():
    return [
        "python", "java", "javascript", "c++", "c#", "php", "ruby", "go", "swift", "kotlin",
        "html", "css", "react", "angular", "vue", "node.js", "express", "django", "flask", "spring",
        "sql", "nosql", "mongodb", "postgresql", "mysql", "sqlite",
        "aws", "azure", "google cloud", "docker", "kubernetes", "terraform",
        "git", "github", "jira", "agile", "scrum",
        "machine learning", "data science", "artificial intelligence", "deep learning", "nlp",
        "tableau", "power bi", "excel", "statistics", "data analysis",
        "communication", "teamwork", "leadership", "problem-solving", "critical thinking",
        "project management", "customer service", "sales", "marketing", "financial analysis"
    ]

def analyze_resume(resume_text, job_description_text):
    # Preprocess texts
    processed_resume = preprocess_text(resume_text)
    processed_jd = preprocess_text(job_description_text)

    # Use spaCy for NER and general processing
    resume_doc = nlp(resume_text)
    jd_doc = nlp(job_description_text)

    # --- Skill Extraction and Matching ---
    common_skills = get_common_skills()
    
    # Extract skills from job description
    jd_skills = set()
    for skill in common_skills:
        if skill in processed_jd:
            jd_skills.add(skill)
    # Also try to extract multi-word skills directly from JD using spaCy's noun chunks or custom patterns
    for chunk in jd_doc.noun_chunks:
        chunk_text = chunk.text.lower()
        if any(s in chunk_text for s in jd_skills) or any(s == chunk_text for s in common_skills): # Refine this logic
             jd_skills.add(chunk_text)

    # Extract skills from resume
    resume_skills = set()
    for skill in common_skills:
        if skill in processed_resume:
            resume_skills.add(skill)
    for chunk in resume_doc.noun_chunks:
        chunk_text = chunk.text.lower()
        if any(s in chunk_text for s in resume_skills) or any(s == chunk_text for s in common_skills): # Refine this logic
             resume_skills.add(chunk_text)

    # Clean up jd_skills and resume_skills to only include actual skills
    jd_skills = {s for s in jd_skills if len(s) > 1 and not s.isdigit() and s not in stopwords.words('english')}
    resume_skills = {s for s in resume_skills if len(s) > 1 and not s.isdigit() and s not in stopwords.words('english')}

    matched_skills = jd_skills.intersection(resume_skills)
    missing_skills = jd_skills.difference(resume_skills)

    # --- ATS Compatibility Score ---
    # This is a simplified score based on keyword/skill matching
    total_jd_skills = len(jd_skills)
    if total_jd_skills == 0: # Avoid division by zero
        ats_score = 0
    else:
        ats_score = (len(matched_skills) / total_jd_skills) * 100
    ats_score = round(ats_score, 2)

    # --- Education and Experience Extraction (simplified) ---
    education = []
    experience = []

    # Simple keyword-based extraction for sections
    resume_lines = resume_text.split('\n')
    current_section = None
    for line in resume_lines:
        line_lower = line.lower()
        if 'education' in line_lower and len(line_lower) < 20: # Heuristic for section header
            current_section = 'education'
            continue
        elif 'experience' in line_lower and len(line_lower) < 20:
            current_section = 'experience'
            continue
        elif 'skills' in line_lower and len(line_lower) < 20:
            current_section = 'skills'
            continue
        
        if current_section == 'education' and line.strip() and not ('experience' in line_lower or 'skills' in line_lower):
            education.append(line.strip())
        elif current_section == 'experience' and line.strip() and not ('education' in line_lower or 'skills' in line_lower):
            experience.append(line.strip())
    
    # Further process education/experience using spaCy's NER if more detail is needed
    # For this beginner project, we'll keep it as raw lines from sections.

    # --- Keyword Analysis (Top keywords from resume) ---
    resume_words = [token.lemma_ for token in resume_doc if token.is_alpha and not token.is_stop and not token.is_punct]
    keyword_counts = Counter(resume_words).most_common(10)
    top_keywords = [word for word, count in keyword_counts]

    # --- Suggestions for Improvement ---
    suggestions = []
    if missing_skills:
        suggestions.append(f"Consider adding/highlighting these skills from the job description: {', '.join(list(missing_skills)[:5])}")
    if ats_score < 50:
        suggestions.append("Your resume's compatibility score is low. Review the job description and tailor your resume more closely.")
    suggestions.append("Quantify your achievements with numbers and metrics where possible.")
    suggestions.append("Ensure your resume is concise and free of grammatical errors.")
    
    # Filter duplicate suggestions
    suggestions = list(dict.fromkeys(suggestions))

    return {
        'ats_score': ats_score,
        'matched_skills': list(matched_skills),
        'missing_skills': list(missing_skills),
        'extracted_education': education,
        'extracted_experience': experience,
        'top_resume_keywords': top_keywords,
        'suggestions': suggestions
    }


# --- Routes --- #

@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html', title='Welcome')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'danger')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You are now able to log in', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=request.form.get('remember_me'))
            next_page = request.args.get('next')
            flash('Login successful!', 'success')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('login.html', title='Login')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', title='Dashboard')

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_resume():
    if request.method == 'POST':
        # Check if the post request has the file part
        if 'resume_file' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
        file = request.files['resume_file']
        job_description = request.form.get('job_description')

        if not job_description or len(job_description.strip()) < 50:
            flash('Please provide a comprehensive job description (at least 50 characters).', 'warning')
            return redirect(request.url)

        # If the user does not select a file, the browser submits an
        # empty file without a filename.
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            original_filename = secure_filename(file.filename)
            # Create a unique filename to prevent overwriting
            unique_filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{current_user.id}_{original_filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)

            extracted_text = None
            if original_filename.endswith('.pdf'):
                extracted_text = extract_text_from_pdf(filepath)
            elif original_filename.endswith('.docx'):
                extracted_text = extract_text_from_docx(filepath)
            
            if extracted_text is None or not extracted_text.strip():
                flash('Could not extract text from your resume. Please try another file.', 'danger')
                os.remove(filepath) # Clean up uploaded file if text extraction fails
                return redirect(request.url)
            
            # Perform analysis
            try:
                analysis_results = analyze_resume(extracted_text, job_description)
                
                new_resume = Resume(
                    user_id=current_user.id,
                    filename=unique_filename,
                    original_filename=original_filename,
                    job_description=job_description,
                    extracted_text=extracted_text
                )
                new_resume.set_analysis_result(analysis_results)
                db.session.add(new_resume)
                db.session.commit()

                flash('Resume uploaded and analyzed successfully!', 'success')
                return redirect(url_for('analysis_result', resume_id=new_resume.id))
            except Exception as e:
                app.logger.error(f"Error during resume analysis: {e}")
                flash('An error occurred during analysis. Please try again.', 'danger')
                os.remove(filepath) # Clean up uploaded file if analysis fails
                return redirect(request.url)
        else:
            flash('Invalid file type. Please upload a PDF or DOCX file.', 'danger')
            return redirect(request.url)
    return render_template('upload.html', title='Upload Resume')

@app.route('/analysis_result/<int:resume_id>')
@login_required
def analysis_result(resume_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first_or_404()
    analysis = resume.get_analysis_result()
    return render_template('analysis_result.html', title='Analysis Result', resume=resume, analysis=analysis)

@app.route('/history')
@login_required
def resume_history():
    resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).all()
    return render_template('resume_history.html', title='Resume History', resumes=resumes)

@app.route('/download_report/<int:resume_id>')
@login_required
def download_report(resume_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first_or_404()
    analysis = resume.get_analysis_result()

    if not analysis:
        flash('No analysis data available for this resume.', 'danger')
        return redirect(url_for('analysis_result', resume_id=resume_id))

    report_content = f"AI Resume Analysis Report for {resume.original_filename}\n\n"
    report_content += f"Job Description: {resume.job_description[:200]}...\n"
    report_content += f"Uploaded At: {resume.uploaded_at.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    report_content += f"--- ATS Compatibility Score ---\n{analysis['ats_score']:.2f}%\n\n"
    report_content += f"--- Matched Skills ---\n{', '.join(analysis['matched_skills'])}\n\n"
    report_content += f"--- Missing Skills (from Job Description) ---\n{', '.join(analysis['missing_skills']) if analysis['missing_skills'] else 'None'}\n\n"
    report_content += f"--- Extracted Education ---\n{ '\n'.join(analysis['extracted_education']) if analysis['extracted_education'] else 'None'}\n\n"
    report_content += f"--- Extracted Experience ---\n{ '\n'.join(analysis['extracted_experience']) if analysis['extracted_experience'] else 'None'}\n\n"
    report_content += f"--- Top Resume Keywords ---\n{', '.join(analysis['top_resume_keywords'])}\n\n"
    report_content += f"--- Suggestions for Improvement ---\n{ '\n'.join(analysis['suggestions'])}\n"

    response = make_response(report_content)
    response.headers["Content-Disposition"] = f"attachment; filename=report_{resume.id}.txt"
    response.headers["Content-type"] = "text/plain"
    return response

if __name__ == '__main__':
    with app.app_context():
        db.create_all() # Ensure tables are created on app startup if they don't exist
    app.run(debug=True)
