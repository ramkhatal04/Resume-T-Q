1. Create a project folder and place the files from this repo inside it.
2. (Optional) Create a virtual environment: python -m venv venv
3. Activate the virtual environment:
4. On Linux/macOS run: source venv/bin/activate
5. On Windows run: venv\Scripts\activate
6. Install dependencies: pip install -r requirements.txt
7. (Optional) Create a .env file in the project root and add OPENAI_API_KEY=your_api_key if you want OpenAI usage.
8. Run the Flask server: python app.py
9. The server will start on http://0.0.0.0:5000 by default (or FLASK_RUN_HOST and FLASK_RUN_PORT if set).
10. To add a candidate send a POST request to /add-candidate with JSON body:
{
  "name": "Alice",
  "skills": "Python, Flask, SQL",
  "experience": "3 years - Mid",
  "additional_info": "Optional notes"
}
11. To list all candidates send a GET request to /candidates
12. To generate PDFs for a candidate send a POST request to /generate/<candidate_id>
13. When generation completes two PDF files will be created in the generated_pdfs/ directory:
- candidate_<id>_tasks.pdf
- candidate_<id>_questions.pdf
14. If you want to use the OpenAI API set OPENAI_API_KEY in your environment. If not set, a safe placeholder generator will be used.
15. For deployment consider using gunicorn or another WSGI server and set environment variables appropriately.
