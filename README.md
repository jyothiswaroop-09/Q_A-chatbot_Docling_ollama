## 📄PDF Reading Using  Docling + Ollama: Document Q&A App

This project is a Streamlit application that uses Docling for document parsing and Ollama for local LLM inference.
It allows you to upload a PDF, automatically extract text and tables, and then ask questions in natural language.

## 🚀 Features
```
✅ Upload PDFs directly from the Streamlit interface
✅ Extract text + tables using Docling
✅ Chunk content and store in FAISS for efficient retrieval
✅ Query documents using Ollama models (e.g., mistral, llama2)
✅ Simple one-file setup (app.py)
```
## 📂 Project Structure
```
├── app.py          # Streamlit application  
├── requirements.txt
├── README.md  
└── sample_docs/    # Example PDFs for testing (optional)  
```
## ⚙️ Installation
```
1. Clone the repository
git clone(https://github.com/jyothiswaroop-09/Q_A-chatbot_Docling_ollama)
cd docling-ollama-qa
2. Create & activate environment
conda create -n docling_qa python=3.10 -y
conda activate docling_qa
3. Install dependencies
pip install -r requirements.txt
4. Install Ollama
Download from Ollama official site
Example (Linux/Mac):
curl -fsSL https://ollama.ai/install.sh | sh
5. Pull a model
ollama pull mistral
(You can use llama2, codellama, or others too.)
```
## ▶️ Usage

Run the app:
streamlit run app.py
```
Steps:
Open the web UI in your browser.
Upload a PDF file.
The app extracts text and tables.
Type your question in the input box.
Ollama generates the answer from document context.
```
## 📊 Example
```
PDF Uploaded: Financial Report 2023
User Question:
"What was the company’s net profit in 2023?"
Answer:
"The net profit in 2023 was $5.2M, found in the financial summary table on page 12."
```
## 📦 Requirements
```
Python 3.9+
Ollama installed locally
Dependencies in requirements.txt:
streamlit==1.28.0
python-dotenv==1.0.1
docling==0.1.5
langchain==0.1.129
langchain-community==0.1.11
faiss-cpu==1.7.4
pandas==2.1.0
numpy==1.26.0
```
## 🔮 Future Enhancements
```
Multi-document support
Save Q&A history
Export answers to CSV
```
## 🤝 Acknowledgements
```
Docling
Ollama
LangChain
```
