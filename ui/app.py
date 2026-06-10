import streamlit as st
import requests

st.title("🤖 Resume Evaluation App")

uploaded_file = st.file_uploader("Upload your resume (PDF format)", type=["pdf"])

if uploaded_file is not None:
    st.success("File uploaded: " + uploaded_file.name)

if st.button("Process Resume"):
    if uploaded_file is None:
        st.error("Please upload a PDF resume before processing.")
    else:
        with st.spinner("Evaluating resume..."):
            response = requests.post(
                "http://localhost:8000/screening/",
                files={"resume": uploaded_file}
            )

        if response.status_code == 200:
            response_data = response.json()
            print("API Response:", response_data)  # ✅ debug

            if response_data.get("error"):
                st.error("Error: " + response_data.get("error"))
            else:
                st.success("✅ Resume processed successfully!")

                # ✅ Candidate Status with color
                status = response_data.get("candidate_status", "N/A")
                if status == "Selected":
                    st.success(f"🎯 Candidate Status: **{status}**")
                else:
                    st.error(f"❌ Candidate Status: **{status}**")

                # ✅ Skill Match Percentage
                skill_pct = response_data.get("skill_match_percentage", 0)
                st.metric("📊 Skill Match", f"{skill_pct} %")

                # ✅ Experience
                experience = response_data.get("experience", "N/A")
                st.metric("💼 Experience", f"{experience} years")

                # ✅ Matched Skills
                matched_skills = response_data.get("matched_skills", [])
                if matched_skills:
                    st.write("✅ **Matched Skills:**")
                    st.write(", ".join(matched_skills))

                # ✅ Feedback
                st.write("📝 **Feedback:**")
                st.info(response_data.get("reason", "N/A"))

        else:
            st.error("Error evaluating resume. Please try again.")
            st.write(response.text)