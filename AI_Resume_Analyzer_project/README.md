# AI Resume Analyzer

An AI-powered web application that helps users optimize their resumes for specific job descriptions. Upload your resume (PDF/DOCX) and a job description to get an ATS (Applicant Tracking System) compatibility score, detailed skill analysis, and actionable suggestions for improvement.

## Features

*   **User Authentication:** Secure registration, login, and logout functionality.
*   **Resume Upload:** Supports PDF and DOCX file formats.
*   **Text Extraction:** Extracts content from uploaded resumes.
*   **Job Description Input:** Allows users to paste job descriptions for comparison.
*   **NLP-Powered Analysis:**
    *   **Skill Extraction:** Identifies skills from both resume and job description.
    *   **ATS Compatibility Score:** Calculates a percentage score based on keyword and skill matching.
    *   **Missing Skills:** Highlights skills present in the job description but not found in the resume.
    *   **Education & Experience Extraction:** Basic extraction of these sections.
    *   **Top Keywords:** Identifies key terms in the resume.
*   **Personalized Suggestions:** Provides actionable feedback for resume improvement.
*   **Dashboard & History:** User dashboard to manage uploads and review past analyses.
*   **Downloadable Reports:** Generate a text report of the analysis results.
*   **Responsive Design:** Built with Bootstrap for a great user experience on any device.

## Technology Stack

*   **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login
*   **Database:** SQLite
*   **NLP:** `spaCy`, `NLTK`, `PyPDF2`, `python-docx`
*   **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5

## Setup Instructions

Follow these steps to get the project up and running on your local machine.

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/ai-resume-analyzer.git
cd ai-resume-analyzer
```

### 2. Create a Virtual Environment

It's recommended to use a virtual environment to manage project dependencies.

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

*   **Windows:**
    ```bash
    .\venv\Scripts\activate
    ```
*   **macOS/Linux:**
    ```bash
    source venv/bin/activate
    ```

### 4. Install Dependencies

Install the required Python packages using `pip`:

```bash
pip install -r requirements.txt
```

### 5. Download NLTK Data and spaCy Model

The NLP components require specific data and models. Run these commands:

```bash
python -m nltk.downloader stopwords wordnet omw-1.4
python -m spacy download en_core_web_sm
```

### 6. Configure Environment Variables

Create a `.env` file in the root directory of the project based on `.env.example`:

```bash
# .env
SECRET_KEY='your_super_secret_key_here' # Generate a strong, random key
DATABASE_URL='sqlite:///site.db'
```

Replace `'your_super_secret_key_here'` with a long, random string. You can generate one with Python:

```python
import os
print(os.urandom(24).hex())
```

### 7. Initialize the Database

The application will automatically create the SQLite database file (`site.db`) and tables on the first run if they don't exist. You don't need a separate migration step for this simple setup.

### 8. Run the Application

Start the Flask development server:

```bash
python app.py
```

The application will be accessible at `http://127.0.0.1:5000/`.

## Usage

1.  **Register/Login:** Create a new account or log in if you already have one.
2.  **Dashboard:** Navigate to your personal dashboard.
3.  **Upload Resume:** Go to the "Upload Resume" page.
4.  **Select File:** Choose your resume in PDF or DOCX format.
5.  **Paste Job Description:** Copy and paste the full job description into the provided text area.
6.  **Analyze:** Click "Analyze Resume" to get your ATS compatibility score, skill breakdown, and suggestions.
7.  **Review History:** All your past analyses are saved and can be reviewed from the "History" page.
8.  **Download Report:** On the analysis result page, you can download a text report of the findings.

## Project Structure

```
ai-resume-analyzer/
├── app.py                  # Main Flask application file, routes, and NLP logic
├── config.py               # Application configurations
├── models.py               # SQLAlchemy database models
├── requirements.txt        # Python dependency list
├── .env.example            # Example environment variables file
├── README.md               # Project README file
├── static/
│   ├── css/
│   │   └── style.css       # Custom CSS styles
│   └── js/
│       └── main.js         # Custom JavaScript (minimal for this project)
└── templates/
    ├── base.html           # Base template with common header, footer, and navigation
    ├── index.html          # Landing page
    ├── login.html          # User login form
    ├── register.html       # User registration form
    ├── dashboard.html      # User's personal dashboard
    ├── upload.html         # Resume and job description upload form
    ├── analysis_result.html # Displays detailed resume analysis results
    └── resume_history.html  # Lists user's past resume analyses
```

## Contributing

Feel free to fork the repository, open issues, or submit pull requests with improvements and bug fixes. For major changes, please open an issue first to discuss what you would like to change.

## License

This project is open-source and available under the MIT License.
