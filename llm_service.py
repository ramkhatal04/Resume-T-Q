import os
import json
from typing import Tuple, Dict

# Exact original prompt (kept for reference if you later use OpenAI)
PROMPT = """You are an AI assistant designed to automatically generate personalized technical Tasks and Interview Questions for a candidate.
You will receive candidate information retrieved from a database (name, skills, experience, and other optional fields).
Your job is to analyze the candidate’s skill set and experience level, then produce:

### TASK_DOCUMENT
Candidate Name: <name>

<Provide all tasks here in bullet points and/or numbered sections>
---------------------------------------------------------------

### QUESTIONS_DOCUMENT
Candidate Name: <name>

<Provide all questions here in bullet points and/or numbered sections>
---------------------------------------------------------------

Rules:
- Make tasks and questions only based on the skills and experience provided.
- Do NOT invent skills that are not listed.
- Ensure both documents are high quality and suitable for generating separate PDFs.
- Keep the content professional and concise.
- Ensure task complexity aligns with the candidate’s experience level.

You will be given the following input:
Candidate Name
Skills
Experience
Any additional notes

Generate both documents accordingly.
"""

def _placeholder_generator(candidate: Dict) -> Tuple[str, str]:
    """
    Deterministic, local generator used when OpenAI is not available.
    NOW: Generates ONE detailed full-stack project that uses ALL skills together.
    Ensures different candidates get different project names by using their id.
    """
    name = candidate.get("name", "Candidate")
    cid = candidate.get("id") or candidate.get("candidate_id") or 0
    skills_raw = candidate.get("skills", "") or ""
    experience = candidate.get("experience", "") or ""
    additional = candidate.get("additional_info") or ""

    skills = [s.strip() for s in skills_raw.replace(";", ",").split(",") if s.strip()]
    skills_list_str = ", ".join(skills) if skills else "the listed technologies"

    # Determine a rough experience level
    exp_lower = experience.lower()
    if any(k in exp_lower for k in ["senior", "lead", "5+", "6+", "7+"]):
        level = "Senior"
    elif any(k in exp_lower for k in ["mid", "3+", "4+"]):
        level = "Mid"
    else:
        level = "Junior"

    # Pick a project idea based on candidate id (ensures uniqueness across candidates)
    base_projects = [
        "Smart Event Booking Platform",
        "Online Learning Management System",
        "Job Application Tracking Portal",
        "Personal Finance & Budgeting Dashboard",
        "Smart Restaurant Ordering System",
        "Fitness & Diet Tracking Web App",
        "Travel Itinerary Planner",
    ]
    # Use id to choose project; fall back to 0 if id is missing
    idx = int(cid) % len(base_projects) if cid else 0
    project_name = base_projects[idx]

    # TASK_DOCUMENT: ONE detailed project
    t_lines = [f"### TASK_DOCUMENT\nCandidate Name: {name}\n"]
    t_lines.append(f"1. Project Name: {project_name}")
    t_lines.append("")
    t_lines.append("2. Project Overview:")
    t_lines.append(
        f"   Build a full-stack web application called '{project_name}' that demonstrates your ability "
        f"to design, implement, and integrate all parts of a system using {skills_list_str}."
    )
    t_lines.append("")
    t_lines.append("3. Technologies & Skills Used:")
    if skills:
        for s in skills:
            t_lines.append(f"   - {s}: clearly show where this is used in the project.")
    else:
        t_lines.append("   - Use the listed technologies in a meaningful way throughout the project.")
    t_lines.append("")
    t_lines.append("4. Step-by-Step Implementation Plan:")
    t_lines.append("   Backend:")
    t_lines.append("     - Design the core domain models/entities (e.g., users, items, bookings, orders, etc.).")
    t_lines.append("     - Expose RESTful or JSON-based APIs for create/read/update/delete operations.")
    t_lines.append("     - Implement input validation and basic error handling.")
    t_lines.append("")
    t_lines.append("   Frontend:")
    t_lines.append("     - Build a responsive UI with views for listing data, viewing details, and editing/creating records.")
    t_lines.append("     - Integrate with the backend APIs for all data operations.")
    t_lines.append("")
    t_lines.append("   Database:")
    t_lines.append("     - Design tables/collections to store core entities.")
    t_lines.append("     - Ensure relationships and indexes are appropriate.")
    t_lines.append("")
    t_lines.append("   Integration & Extras:")
    t_lines.append("     - Add basic authentication (login/logout) if possible.")
    t_lines.append("     - Add simple filtering/search for key entities.")
    t_lines.append("")
    t_lines.append("5. Detailed Task Steps for the Candidate:")
    t_lines.append("   - Step 1: Write a short design document describing your architecture and main components.")
    t_lines.append("   - Step 2: Implement the backend APIs and test them using a tool like Postman or curl.")
    t_lines.append("   - Step 3: Implement the frontend screens and connect them to the APIs.")
    t_lines.append("   - Step 4: Set up the database schema and seed some sample data.")
    t_lines.append("   - Step 5: Write a README explaining how to run the project, including setup and commands.")
    t_lines.append("   - Step 6: Add at least a few automated or manual test cases and mention them in the README.")
    t_lines.append("")
    t_lines.append("6. Expected Outputs / Acceptance Criteria:")
    t_lines.append("   - The application starts without errors and is accessible in a browser.")
    t_lines.append("   - A user can perform core flows end-to-end (e.g., create and manage an event/booking/order/etc.).")
    t_lines.append("   - All listed skills are demonstrably used in the implementation.")
    t_lines.append("   - The README clearly explains how to install, run, and test the system.")
    if additional:
        t_lines.append("")
        t_lines.append("Notes from profile:")
        t_lines.append(f"   - {additional}")

    task_text = "\n".join(t_lines)

    # QUESTIONS_DOCUMENT: tie questions to this ONE project
    q_lines = [f"### QUESTIONS_DOCUMENT\nCandidate Name: {name}\n"]
    q_lines.append(f"1. Explain the overall architecture you would use for '{project_name}'.")
    q_lines.append("2. How do you plan to divide responsibilities between frontend and backend?")
    q_lines.append("3. How will you structure the database for this project and why?")
    q_lines.append("4. Describe how each listed skill/technology is used in your implementation.")
    q_lines.append("5. What potential performance or scalability issues might appear and how would you address them?")
    q_lines.append("6. How would you test the most critical parts of the system?")

    question_text = "\n".join(q_lines)
    return task_text, question_text

    """
    Deterministic, local generator used when OpenAI is not available.
    Produces project-style tasks (unique per skill) and matching questions.
    """
    name = candidate.get("name", "Candidate")
    skills_raw = candidate.get("skills", "") or ""
    experience = candidate.get("experience", "") or ""
    additional = candidate.get("additional_info") or ""

    skills = [s.strip() for s in skills_raw.replace(";", ",").split(",") if s.strip()]

    # Determine a rough experience level
    exp_lower = experience.lower()
    if any(k in exp_lower for k in ["senior", "lead", "5+", "6+", "7+"]):
        level = "Senior"
    elif any(k in exp_lower for k in ["mid", "3+", "4+"]):
        level = "Mid"
    else:
        level = "Junior"

    # Build TASK_DOCUMENT with creative project names tailored to each skill
    t_lines = [f"### TASK_DOCUMENT\nCandidate Name: {name}\n"]
    for i, s in enumerate(skills, 1):
        proj_name = ""
        # small mapping to produce nicer project names
        key = s.lower()
        if "python" in key and "flask" not in key:
            proj_name = "Automatic Food Suggestion System"
        elif "flask" in key:
            proj_name = "Mini Job Portal API Service"
        elif "sql" in key or "mysql" in key:
            proj_name = "Student Attendance Database & Reporting"
        elif "react" in key or "javascript" in key:
            proj_name = "Interactive To-Do Web App (React)"
        elif "node" in key:
            proj_name = "Realtime Chat Backend (Node.js)"
        elif "devops" in key or "docker" in key or "kubernetes" in key:
            proj_name = "CI/CD + Container Deployment Demo"
        elif "machine" in key or "pandas" in key or "data" in key:
            proj_name = "Sales Forecasting with Machine Learning"
        elif "ui/ux" in key or "figma" in key or "adobe" in key:
            proj_name = "E-commerce Product Page Redesign Prototype"
        else:
            proj_name = f"{s} Mini Project"

        difficulty = {
            "Senior": "High — production concerns, scaling and robustness",
            "Mid": "Medium — solid functionality, tests and documentation",
            "Junior": "Low — implement core functionality and explanations"
        }[level]

        t_lines.append(f"{i}. Project Name: {proj_name}")
        t_lines.append(f"   Skill Tested: {s}")
        t_lines.append(f"   Description: Build a small working prototype that demonstrates core {s} abilities.")
        t_lines.append(f"   Difficulty: {difficulty}")
        t_lines.append("   Steps:")
        t_lines.append("     1) Design the solution and required components.")
        t_lines.append("     2) Implement the core functionality.")
        t_lines.append("     3) Add basic tests and a README with run instructions.")
        t_lines.append("   Expected output: A runnable prototype (or sample outputs) and README with test cases.\n")

    if not skills:
        t_lines.append("No skills listed — cannot generate skill-specific projects.")

    if additional:
        t_lines.append("Notes:")
        t_lines.append(additional)
        t_lines.append("")

    task_text = "\n".join(t_lines)

    # Build QUESTIONS_DOCUMENT mapped to each project
    q_lines = [f"### QUESTIONS_DOCUMENT\nCandidate Name: {name}\n"]
    q_idx = 1
    for s in skills:
        q_lines.append(f"{q_idx}. For the project testing {s}: describe your proposed architecture and why you chose it.")
        q_idx += 1
        q_lines.append(f"{q_idx}. For the project testing {s}: list 3 acceptance criteria and how you would validate them.")
        q_idx += 1
        q_lines.append(f"{q_idx}. For the project testing {s}: what potential edge cases or failure modes do you anticipate and how would you mitigate them?")
        q_idx += 1

    if not skills:
        q_lines.append("No skills listed — cannot generate skill-specific questions.")

    question_text = "\n".join(q_lines)
    return task_text, question_text


def generate_documents(candidate: Dict) -> Tuple[str, str]:
    """
    Public: generate documents using placeholder generator.
    This keeps the original API available for other code.
    """
    return _placeholder_generator(candidate)


def generate_documents_with_prompt(candidate: Dict, task_prompt_override: str) -> Tuple[str, str]:
    """
    Generate task and question documents using a custom prompt.
    This implementation ignores external OpenAI and uses the placeholder logic,
    but formats output according to the override (keeps compatibility).
    """
    # We prefer to use the placeholder generator but respect override by
    # adding the override as a header in the TASK_DOCUMENT if present.
    task_text, question_text = _placeholder_generator(candidate)

    # If a custom prompt is provided, prepend it as instruction header inside TASK_DOCUMENT.
    if task_prompt_override and isinstance(task_prompt_override, str):
        header = f"/* Prompt instructions used: */\n{task_prompt_override.strip()}\n\n"
        task_text = header + task_text

    return task_text, question_text
