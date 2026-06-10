from fastapi import FastAPI, UploadFile
from fastapi.responses import JSONResponse
from app.parsepdf import parse_pdf
from app.agent.resume_extractor_agent import analyze_resume
from app.agent.jd_extractor_agent import analyze_jd
from app.agent.candidate_evaluation_agent import evaluate_candidate
import json
import os
import re

app = FastAPI()

# ✅ Absolute path to JD file
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JD_PATH  = os.path.join(BASE_DIR, "resources", "job_description.pdf")


@app.post("/screening/")
async def upload_resume(resume: UploadFile):

    try:
        print("Received resume file:", resume.filename)

        # Step 1 - Parse Resume
        resume_text = parse_pdf(resume.file)
        print("✅ Resume parsed:", resume_text[:100])

        # Step 2 - Analyze Resume
        candidate_details = analyze_resume(resume_text)
        print("✅ Candidate details:", candidate_details)

        # Step 3 - Parse JD
        if not os.path.exists(JD_PATH):
            return JSONResponse(
                status_code=404,
                content={"error": f"JD file not found: {JD_PATH}"}
            )

        with open(JD_PATH, "rb") as file:
            jd_text = parse_pdf(file)
        print("✅ JD parsed:", jd_text[:100])

        # Step 4 - Analyze JD
        jd_details = analyze_jd(jd_text)
        print("✅ JD details:", jd_details)

        # Step 5 - Evaluate Candidate
        evaluation = evaluate_candidate(candidate_details, jd_details)
        print("✅ Evaluation result:", evaluation)

        # Step 6 - Parse JSON safely ✅ UPDATED
        try:
            clean = evaluation.strip()

            # ✅ Extract JSON block using regex (handles extra text around JSON)
            match = re.search(r'\{.*\}', clean, re.DOTALL)
            if match:
                clean = match.group(0)
                result_json = json.loads(clean)
            else:
                return JSONResponse(content={"result": evaluation})

        except json.JSONDecodeError:
            return JSONResponse(content={"result": evaluation})

        return JSONResponse(content=result_json)

    except Exception as e:
        import traceback
        print("❌ ERROR:", traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )