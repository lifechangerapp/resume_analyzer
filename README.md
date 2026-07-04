# 📄 AI Resume Analyzer

An intelligent, offline-first resume analyzer that lets you upload any PDF resume and get a comprehensive analysis from an AI HR expert. Powered by Retrieval-Augmented Generation (RAG) with a local LLM (Ollama) and FAISS vector search for fast, accurate insights.

![GitHub](https://img.shields.io/github/license/lifechangerapp/ai-resume-analyzer)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-_LOCAL_LLM-green)
![FAISS](https://img.shields.io/badge/FAISS-Vector_Search-orange)

## Features

- 📄 **PDF Upload** – Drag & drop or browse any PDF resume file
- 🤖 **AI-Powered Analysis** – Get expert HR insights using local LLM (no API keys needed)
- 📊 **Comprehensive Analysis** – 11 key areas of resume evaluation:
  - Professional Summary
  - Candidate Strengths
  - Weaknesses & Areas for Improvement
  - Technical Skills
  - Soft Skills
  - Missing Skills Analysis
  - ATS Compatibility Score (0-100)
  - Suggested Improvements
  - Recommended Job Roles
  - Interview Questions based on Resume
  - Overall Resume Rating (0-100)
- 🔒 **Offline AI Processing** – No internet required after model download
- ⚡ **Fast Local Inference** – Optimized for low-latency responses
- 📋 **Exportable Results** – View and save your analysis
- 🎨 **Clean Streamlit UI** – Modern, professional interface
- 🔍 **Source Transparency** – See which parts of your resume contributed to each insight

## Architecture

```mermaid
flowchart LR
    A([User]) --> B(Upload PDF Resume)
    B --> C(Extract Text)
    C --> D(Split into Chunks)
    D --> E(Generate Embeddings)
    E --> F[(FAISS Vector Store)]
    F --> G[LLM Analysis]
    G --> H([Analysis Results])
    
    style A fill:#f9f,stroke:#333
    style H fill:#9f9,stroke:#333
```

### Workflow
1. **Upload** – User selects a PDF resume via the Streamlit interface.
2. **Extract** – Text is pulled from each page using PyPDF.
3. **Chunk** – The raw text is split into overlapping segments for better context.
4. **Embed** – Each chunk is converted into a vector using a sentence‑transformer model.
5. **Store** – Vectors are indexed in a FAISS store for rapid similarity lookup.
6. **Analyze** – The LLM (Ollama) analyzes the resume using specialized prompts to extract insights.
7. **Present** – Results are displayed in an organized, easy-to-understand format.

## Tech Stack

| Category       | Technology          | Purpose |
|----------------|---------------------|---------|
| **Language**   | Python 3.9+         | Core logic |
| **Framework**  | Streamlit           | Interactive UI |
| **LLM**        | Ollama (Llama 3.2)  | Local language model |
| **Embeddings** | LangChain Ollama    | Text → vector |
| **Vector Store**| FAISS               | Similarity search |
| **PDF Parsing**| PyPDF               | Extract text from PDF |
| **Orchestration**| LangChain         | RAG pipeline components |
| **Version Control**| Git             | Source code management |

## Installation

Follow these steps to run the project locally.

```bash
# 1️⃣ Clone the repository
git clone https://github.com/yourusername/ai-resume-analyzer.git
cd ai-resume-analyzer

# 2️⃣ Create a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3️⃣ Install Python dependencies
pip install -r requirements.txt

# 4️⃣ Install Ollama (https://ollama.com)
#    Windows: Download installer from ollama.com
#    macOS: brew install ollama
#    Linux: curl -fsSL https://ollama.com/install.sh | sh

# 5️⃣ Pull the LLM model (run after Ollama installation)
ollama pull llama3.2
ollama pull nomic-embed-text  # For embeddings

# 6️⃣ Launch the Streamlit app
streamlit run app.py
```

## Usage

1. **Upload a Resume** – Click “Browse files” in the sidebar and select a PDF resume.
2. **Wait for Analysis** – The app will extract text, create chunks, build the vector store, and run the AI analysis (status shown in sidebar).
3. **View Results** – Explore the analysis results across multiple tabs:
   - **Overview**: Professional summary, ratings, and key metrics
   - **Skills & Experience**: Technical skills, soft skills, and missing skills analysis
   - **Recommendations**: Suggested improvements and recommended job roles
   - **Interview Prep**: Potential interview questions based on your resume
   - **Raw Data**: The complete JSON analysis for developers
4. **Take Action** – Use the insights to improve your resume and prepare for interviews.

## Project Structure

```
ai-resume-analyzer/
├─ app.py                  # Main Streamlit UI (file uploader, results display)
├─ resume_reader.py        # PDF text extraction (reused from PDF Reader)
├─ text_splitter.py        # Chunking logic (unchanged)
├─ embeddings.py           # Embedding generation (unchanged)
├─ vector_store.py         # FAISS index creation/query (unchanged)
├─ resume_analyzer.py      # Core resume analysis logic
├─ chatbot.py              # LLM wrapper and question answering (reused)
├─ query_rewriter.py       # Optional query optimization (reused)
├─ requirements.txt        # Python dependencies
├─ README.md               # This file
├─ LICENSE                 # MIT License
├─ .gitignore              # Git ignore rules
└─ assets/                 # Placeholder for screenshots
```

## Future Improvements

- 📄 **Multiple Resume Support** – Compare several resumes side-by-side
- 📊 **Analysis History** – Save and compare analyses over time
- ☁️ **Cloud Deployment** – Dockerize and deploy to AWS/GCP/Azure
- 📱 **Mobile App** – Native mobile interface using Flutter/React Native
- 🔧 **Customizable Analysis** – Let users select which analysis areas to include
- 📈 **Skill Gap Analysis** – Compare skills against specific job descriptions
- 🎯 **Course Recommendations** – Suggest learning resources to fill skill gaps
- 💬 **Follow-up Chat** – Allow users to ask additional questions about their resume

## How It Works (Technical Details)

This resume analyzer uses a Retrieval-Augmented Generation (RAG) approach:

1. **Text Extraction**: Uses `pypdf` to extract text from PDF resumes, preserving page numbers for citation.
2. **Text Chunking**: Applies `RecursiveCharacterTextSplitter` with overlap to maintain context between chunks.
3. **Vector Embeddings**: Converts text chunks to numerical vectors using `nomic-embed-text` model via Ollama.
4. **Similarity Search**: Stores vectors in a FAISS index for efficient similarity retrieval.
5. **LLM Analysis**: Sends relevant chunks to Llama 3.2 with specialized prompts designed to elicit structured resume insights.
6. **Result Parsing**: Extracts and validates JSON responses from the LLM, providing fallbacks for parsing errors.
7. **UI Presentation**: Displays results in an organized tabbed interface using Streamlit.

## Design Principles

- **Reuse Where Possible**: Leverages proven components from the PDF Reader project
- **Modular Architecture**: Each concern (PDF reading, chunking, embeddings, etc.) is separated
- **Offline-First**: All processing happens locally using Ollama - no data leaves your machine
- **Error Handling**: Graceful degradation with informative error messages
- **Extensible Design**: Easy to add new analysis types or modify existing ones
- **User-Centric**: Focuses on actionable insights rather than just raw data

## Customization

To modify the analysis:
1. Edit the prompts in `resume_analyzer.py`'s `analyze_resume` function
2. Adjust the JSON schema to include/exclude fields
3. Modify the retrieval parameters (`k`, `fetch_k`) for more/less context
4. Change the LLM model or temperature in `app.py` if needed

## Troubleshooting

- **Model not found**: Make sure you've run `ollama pull llama3.2` and `ollama pull nomic-embed-text`
- **Slow performance**: The first analysis may be slower as models load into memory
- **PDF parsing issues**: Ensure your PDF contains selectable text (not just scanned images)
- **JSON parsing errors**: The system includes fallback handling, but persistent issues may indicate needed prompt adjustments

## License

Distributed under the MIT License. See `LICENSE` for more information.

## Acknowledgements

- Built upon the excellent [AI PDF Chat](https://github.com/lifechangerapp/ai-pdf-chat) project
- Thanks to the Ollama, LangChain, Streamlit, and FAISS communities
- Inspired by HR best practices and resume optimization techniques