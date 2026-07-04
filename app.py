import streamlit as st
from resume_reader import extract_documents
from text_splitter import split_documents
from embeddings import get_embeddings
from vector_store import create_vector_store
from resume_analyzer import analyze_resume
from langchain_ollama import ChatOllama

# Page configuration
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "resume_name" not in st.session_state:
    st.session_state.resume_name = None
if "resume_size" not in st.session_state:
    st.session_state.resume_size = None
if "num_chunks" not in st.session_state:
    st.session_state.num_chunks = None
if "analysis_complete" not in st.session_state:
    st.session_state.analysis_complete = False

# Sidebar
with st.sidebar:
    st.title("📄 AI Resume Analyzer")
    st.caption("Powered by Ollama + LangChain")

    # File uploader
    uploaded_file = st.file_uploader(
        "Upload a Resume (PDF)",
        type="pdf",
        label_visibility="collapsed",
        help="Select a PDF resume to analyze"
    )

    # Process uploaded file
    if uploaded_file is not None:
        # Only process if not already processed or if new file
        if st.session_state.resume_name != uploaded_file.name or st.session_state.vector_store is None:
            with st.status("Analyzing Resume...", expanded=True) as status:
                try:
                    # Read PDF
                    st.write("📖 Reading PDF...")
                    documents = extract_documents(uploaded_file)

                    # Split text
                    st.write("✂️ Splitting text into chunks...")
                    chunks = split_documents(documents)

                    # Get embeddings
                    st.write("🔢 Generating embeddings...")
                    embeddings = get_embeddings()

                    # Create vector store
                    st.write("🗄️ Creating vector store...")
                    vector_store = create_vector_store(chunks, embeddings)

                    # Store in session state
                    st.session_state.vector_store = vector_store
                    st.session_state.resume_name = uploaded_file.name
                    st.session_state.resume_size = uploaded_file.size
                    st.session_state.num_chunks = len(chunks)

                    # Analyze resume
                    st.write("🤖 Analyzing resume with AI...")
                    llm = ChatOllama(model="llama3.2", temperature=0)
                    analysis_result = analyze_resume(vector_store, llm)
                    st.session_state.analysis_result = analysis_result
                    st.session_state.analysis_complete = True

                    status.update(label="✅ Resume analyzed successfully!", state="complete", expanded=False)
                except Exception as e:
                    st.session_state.vector_store = None
                    status.update(label=f"❌ Error analyzing resume: {str(e)}", state="error")

        # Display resume info
        if st.session_state.resume_name:
            st.divider()
            st.subheader("📄 Resume Info")
            st.text(f"Name: {st.session_state.resume_name}")
            st.text(f"Size: {st.session_state.resume_size / 1024:.1f} KB")
            st.text(f"Chunks: {st.session_state.num_chunks}")
    else:
        st.info("👆 Upload a PDF resume to get started")
        # Reset state when no file
        st.session_state.vector_store = None
        st.session_state.resume_name = None
        st.session_state.resume_size = None
        st.session_state.num_chunks = None
        st.session_state.analysis_result = None
        st.session_state.analysis_complete = False

# Main chat interface
st.title("📊 Resume Analysis Results")
st.caption("Get detailed insights about your resume from an AI HR expert")

# Display analysis results
if st.session_state.analysis_complete and st.session_state.analysis_result:
    result = st.session_state.analysis_result

    # Check if there was an error
    if "error" in result:
        st.error(result["error"])
        st.info("Please try again with a different resume or check your Ollama setup.")
    else:
        # Create tabs for different sections
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["📋 Overview", "💪 Skills & Experience", "🎯 Recommendations", "❓ Interview Prep", "📝 Raw Data"])

        with tab1:
            col1, col2 = st.columns([2, 1])

            with col1:
                st.subheader("Professional Summary")
                if result["professional_summary"]:
                    st.write(result["professional_summary"])
                else:
                    st.write("*Not detected in resume*")

                st.subheader("Overall Resume Rating")
                rating = result["overall_resume_rating"]
                # Create a progress bar for the rating
                st.progress(rating / 100)
                st.write(f"**{rating}/100**")

                st.subheader("ATS Compatibility Score")
                ats_score = result["ats_compatibility_score"]
                st.progress(ats_score / 100)
                st.write(f"**{ats_score}/100**")

            with col2:
                st.subheader("Candidate Strengths")
                if result["candidate_strengths"]:
                    for strength in result["candidate_strengths"]:
                        st.markdown(f"✅ {strength}")
                else:
                    st.write("*No strengths detected*")

                st.subheader("Weaknesses/Areas for Improvement")
                if result["weaknesses"]:
                    for weakness in result["weaknesses"]:
                        st.markdown(f"⚠️ {weakness}")
                else:
                    st.write("*No weaknesses detected*")

        with tab2:
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Technical Skills")
                if result["technical_skills"]:
                    # Display as tags or list
                    for skill in result["technical_skills"]:
                        st.markdown(f"`{skill}`")
                else:
                    st.write("*No technical skills detected*")

                st.subheader("Soft Skills")
                if result["soft_skills"]:
                    for skill in result["soft_skills"]:
                        st.markdown(f"💙 {skill}")
                else:
                    st.write("*No soft skills detected*")

            with col2:
                st.subheader("Education & Experience")
                # We could extract more detailed education/experience info here
                # but for now we'll note that detailed analysis would require more specific prompts
                st.info("💡 Detailed education and experience analysis available in the full report")

                st.subheader("Missing Skills")
                if result["missing_skills"]:
                    for skill in result["missing_skills"]:
                        st.markdown(f"❌ {skill}")
                else:
                    st.write("*No missing skills detected*")

        with tab3:
            st.subheader("Suggested Improvements")
            if result["suggested_improvements"]:
                for i, suggestion in enumerate(result["suggested_improvements"], 1):
                    st.markdown(f"{i}. {suggestion}")
            else:
                st.write("*No suggestions available*")

            st.subheader("Recommended Job Roles")
            if result["recommended_job_roles"]:
                for role in result["recommended_job_roles"]:
                    st.markdown(f"💼 {role}")
            else:
                st.write("*No job recommendations available*")

        with tab4:
            st.subheader("Potential Interview Questions")
            if result["interview_questions"]:
                for i, question in enumerate(result["interview_questions"], 1):
                    st.markdown(f"{i}. {question}")
            else:
                st.write("*No interview questions generated*")

        with tab5:
            st.subheader("Raw Analysis Data")
            st.json(result)

else:
    # Show placeholder when no analysis is available
    st.info("👆 Upload a resume PDF in the sidebar to see the analysis results here.")

    # Show what the analysis will include
    with st.expander("📋 What the analysis includes"):
        st.markdown("""
        Once you upload a resume, the AI will analyze it and provide:

        - **Professional Summary**: A 2-3 sentence overview of your background
        - **Candidate Strengths**: Your key strengths identified from the resume
        - **Weaknesses/Areas for Improvement**: Potential gaps or weaknesses
        - **Technical Skills**: Programming languages, tools, technologies you've listed
        - **Soft Skills**: Communication, leadership, teamwork abilities
        - **Missing Skills**: Skills commonly required for your field that may be missing
        - **ATS Compatibility Score**: How well your resume will pass Applicant Tracking Systems (0-100)
        - **Suggested Improvements**: Actionable advice to enhance your resume
        - **Recommended Job Roles**: Positions you're well-suited for based on your experience
        - **Interview Questions**: Potential questions you might be asked in an interview
        - **Overall Resume Rating**: A comprehensive score of your resume's effectiveness (0-100)
        """)

# Developer information (hidden in expander)
with st.sidebar.expander("👨‍💻 Developer Info", expanded=False):
    st.markdown("""
    **Built with:**
    - [Streamlit](https://streamlit.io)
    - [LangChain](https://www.langchain.com)
    - [Ollama](https://ollama.com)
    - [Llama 3.2](https://ai.meta.com/llama/)
    - [FAISS](https://faiss.ai/) for vector storage

    **Features:**
    - Modern, clean interface
    - Comprehensive resume analysis
    - Actionable improvement suggestions
    - Interview preparation help
    - ATS optimization guidance

    **Version:** 1.0.0
    """)

# Footer
st.divider()
st.caption("💡 Tip: For best results, use text-based PDF resumes. Scanned PDFs may require OCR preprocessing.")