import os
import traceback
import zipfile
from datetime import datetime

from flask import Flask, jsonify, request, send_file
from dotenv import load_dotenv

from database import (
    get_all_candidates,
    insert_candidate,
    get_candidate_by_id,
    get_all_candidates_as_dicts,
    delete_all_candidates,
)
from llm_service import generate_documents, generate_documents_with_prompt
from pdf_generator import create_pdf

load_dotenv()

app = Flask(__name__)


# ============================================================
# GET /candidates  -> list all candidates
# ============================================================
@app.route("/candidates", methods=["GET"])
def list_candidates():
    try:
        candidates = get_all_candidates()
        return jsonify({"success": True, "candidates": candidates}), 200
    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================================
# POST /add-candidate  -> insert one candidate
# ============================================================
@app.route("/add-candidate", methods=["POST"])
def add_candidate():
    try:
        data = request.get_json(force=True)
        name = data.get("name")
        skills = data.get("skills")
        experience = data.get("experience")
        additional_info = data.get("additional_info")

        # Basic validation
        if not name or not skills or not experience:
            return jsonify({
                "success": False,
                "error": "name, skills and experience are required fields"
            }), 400

        new_id = insert_candidate(
            name=name,
            skills=skills,
            experience=experience,
            additional_info=additional_info
        )

        return jsonify({"success": True, "id": new_id}), 201

    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================================
# POST /generate/<id>  -> generate PDFs for single candidate
# ============================================================
@app.route("/generate/<int:candidate_id>", methods=["POST"])
def generate_for_candidate(candidate_id):
    try:
        candidate = get_candidate_by_id(candidate_id)
        if not candidate:
            return jsonify({
                "success": False,
                "error": f"Candidate with id {candidate_id} not found"
            }), 404

        # Single detailed full-stack project using ALL skills
        task_prompt = f"""
Generate ONE unique, realistic full-stack project that uses ALL the candidate's listed skills together.

Rules:
- Only ONE project should be generated for this candidate.
- The project must use ALL the skills provided in combination (for example: Java, JavaScript, React, Node.js, HTML, CSS, etc.).
- The project must be different for every candidate, even if skills are the same.
- The task must be detailed and practical, like a real-world assignment.
- Do NOT generate multiple separate tasks. Only one project.
- Provide the output in this structure:

1. Project Name (unique and creative)
2. Project Overview (what this system/app will do)
3. Technologies & Skills Used (explain where each skill is used)
4. Step-by-Step Implementation Plan
   - Backend setup
   - Frontend setup
   - API design
   - Database design
   - Integration steps
5. Detailed Task Steps for the Candidate
   - What exactly the candidate must build
   - How to run and test it
6. Expected Outputs / Acceptance Criteria
   - What must work for the project to be considered complete

Candidate Name: {candidate.get('name')}
Experience: {candidate.get('experience')}
Skills: {candidate.get('skills')}
Notes: {candidate.get('additional_info') or ""}
"""

        # Generate task and question text
        task_text, question_text = generate_documents_with_prompt(candidate, task_prompt)

        # Create PDFs
        safe_base = f"candidate_{candidate_id}"
        tasks_filename = f"{safe_base}_tasks.pdf"
        questions_filename = f"{safe_base}_questions.pdf"

        tasks_path = create_pdf(tasks_filename, task_text)
        questions_path = create_pdf(questions_filename, question_text)

        return jsonify({
            "success": True,
            "tasks_pdf": tasks_path,
            "questions_pdf": questions_path
        }), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================================
# POST /generate-all-zip
# -> generate PDFs for ALL candidates, ZIP them, delete rows, return ZIP
# ============================================================
@app.route("/generate-all-zip", methods=["POST"])
def generate_all_zip():
    """
    1. Fetch ALL candidates from DB.
    2. For each candidate, generate task + question PDFs.
    3. Package all PDFs into one ZIP file.
    4. Delete all candidates from DB.
    5. Return the ZIP file as download.
    """
    try:
        candidates = get_all_candidates_as_dicts()

        if not candidates:
            return jsonify({"success": False, "error": "No candidates found"}), 404

        pdf_paths = []

        # Generate PDFs for each candidate
        for candidate in candidates:
            cid = candidate["id"]

            custom_prompt = f"""
Generate ONE unique, realistic full-stack project that uses ALL the candidate's listed skills together.

Rules:
- Only ONE project should be generated for this candidate.
- The project must use ALL the skills provided in combination (e.g., Java, JavaScript, React, Node.js, HTML, CSS, etc.).
- The project must be different for every candidate, even with same skills.
- The task must be detailed and practical, like a real-world assignment.
- Do NOT generate multiple separate tasks. Only one project.
- Provide the output in this structure:

1. Project Name (unique and creative)
2. Project Overview (what this system/app will do)
3. Technologies & Skills Used (explain where each skill is used)
4. Step-by-Step Implementation Plan
   - Backend setup
   - Frontend setup
   - API design
   - Database design
   - Integration steps
5. Detailed Task Steps for the Candidate
   - What exactly the candidate must build
   - How to run and test it
6. Expected Outputs / Acceptance Criteria
   - What must work for the project to be considered complete

Candidate Name: {candidate['name']}
Experience: {candidate['experience']}
Skills: {candidate['skills']}
Notes: {candidate['additional_info'] or ""}
"""

            task_text, question_text = generate_documents_with_prompt(candidate, custom_prompt)

            base = f"candidate_{cid}"
            tasks_pdf = create_pdf(f"{base}_tasks.pdf", task_text)
            questions_pdf = create_pdf(f"{base}_questions.pdf", question_text)

            pdf_paths.append(tasks_pdf)
            pdf_paths.append(questions_pdf)

        # Create ZIP file in generated_pdfs folder
        zip_dir = os.path.join(os.path.dirname(__file__), "generated_pdfs")
        os.makedirs(zip_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"batch_{timestamp}.zip"
        zip_path = os.path.join(zip_dir, zip_filename)

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            for pdf_file in pdf_paths:
                arcname = os.path.basename(pdf_file)
                zipf.write(pdf_file, arcname=arcname)

        # After ZIP is created, delete individual PDF files
        for pdf_file in pdf_paths:
            try:
                if os.path.exists(pdf_file):
                    os.remove(pdf_file)
            except Exception:
                # If deletion fails, just continue (don't break the flow)
                pass

        # Delete all candidates after successful ZIP creation
        delete_all_candidates()

        # Return ZIP as downloadable file
        return send_file(
            zip_path,
            mimetype="application/zip",
            as_attachment=True,
            download_name=zip_filename,
        )


    except Exception as e:
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


# ============================================================
# Error handlers
# ============================================================
@app.errorhandler(404)
def not_found(e):
    return jsonify({"success": False, "error": "Not found"}), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"success": False, "error": "Method not allowed"}), 405


# ============================================================
# Main entry
# ============================================================
if __name__ == "__main__":
    host = os.getenv("FLASK_RUN_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_RUN_PORT", 5000))
    app.run(host=host, port=port, debug=os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true"))
