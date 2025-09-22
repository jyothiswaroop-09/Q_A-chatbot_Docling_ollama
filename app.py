import os
# ✅ Fix Hugging Face symlink issue on Windows
os.environ["HF_HUB_DISABLE_SYMLINKS"] = "1"
os.environ["HF_HOME"] = "D:/huggingface_cache"  # use a folder you control

import re
import streamlit as st
import tempfile
from dotenv import load_dotenv
from docling.document_converter import DocumentConverter
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import FAISS
from langchain.prompts import PromptTemplate
from langchain.chains.question_answering import load_qa_chain
from langchain_community.llms import Ollama
from langchain_community.embeddings import OllamaEmbeddings

load_dotenv()

# ✅ Extract text + tables using Docling
def get_pdf_text_and_tables(pdf_docs):
    text = ""
    tables = []
    converter = DocumentConverter()

    for pdf in pdf_docs:
        # Save uploaded file to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(pdf.read())
            tmp_path = tmp_file.name

        # Convert PDF → Document
        result = converter.convert(tmp_path)
        doc = result.document

        # Export to markdown text
        text += doc.export_to_markdown() + "\n"

        # ✅ Extract tables (structured)
        for table in doc.tables:
            tables.append(table.export_to_markdown())

        pdf.seek(0)
        os.remove(tmp_path)

    return text, tables

# ✅ Split text
def get_text_chunks(text):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, chunk_overlap=200
    )
    return text_splitter.split_text(text)

# ✅ Create vector store
def get_vector_store(text_chunks):
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    vector_store = FAISS.from_texts(text_chunks, embedding=embeddings)
    vector_store.save_local("faiss_index")

# ✅ Conversation chain with Ollama
def get_conversation_chain(model_name: str):
    prompt_template = """
    You are a helpful assistant. Use the following context to answer the question.
    If the answer is not in the context, say "Answer is not available in the context."

    Context:
    {context}

    Question:
    {question}

    Answer:
    """
    model = Ollama(model=model_name)
    prompt = PromptTemplate(template=prompt_template, input_variables=["context", "question"])
    chain = load_qa_chain(model, chain_type="stuff", prompt=prompt)
    return chain

# ✅ Handle user questions (with table support)
def user_input(user_question, model_name, tables):
    q_lower = user_question.lower()

    # Case 1: Specific table request (e.g., "table 2")
    table_match = re.search(r"table\s*(\d+)", q_lower)
    if table_match:
        table_idx = int(table_match.group(1)) - 1
        if 0 <= table_idx < len(tables):
            st.subheader(f"📊 Extracted Table {table_idx+1}")
            st.markdown(tables[table_idx])
        else:
            st.write(f"⚠️ Table {table_idx+1} not found in uploaded PDFs.")
        return

    # Case 2: All tables request
    if "table" in q_lower and ("full" in q_lower or "complete" in q_lower or "all" in q_lower):
        if tables:
            st.subheader("📊 Extracted Tables")
            for idx, t in enumerate(tables, 1):
                st.markdown(f"**Table {idx}:**")
                st.markdown(t)
        else:
            st.write("⚠️ No tables found in the uploaded PDFs.")
        return

    # Case 3: Normal Q&A with Ollama
    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    if not os.path.exists("faiss_index/index.faiss"):
        st.error("❌ FAISS index not found. Please upload and process PDFs first.")
        return

    new_db = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)
    docs = new_db.similarity_search(user_question)

    chain = get_conversation_chain(model_name)
    response = chain.run({"input_documents": docs, "question": user_question})
    st.write("Reply: ", response)

# ✅ Streamlit main app
def main():
    st.set_page_config("Chat with multiple PDFs - Ollama + Docling")
    st.header("📄 Chat with Multiple PDFs using Docling + Ollama")

    tables = []  # keep extracted tables here

    # Sidebar
    with st.sidebar:
        st.title("⚙️ Settings")
        model_choice = st.selectbox(
            "Choose Ollama Model",
            ["llama2:7b", "llama3", "mistral", "gemma"]
        )
        pdf_docs = st.file_uploader(
            "Upload your PDF files here", accept_multiple_files=True, type=["pdf"]
        )
        if st.button("Submit & Process"):
            if pdf_docs:
                with st.spinner("Processing..."):
                    raw_text, tables = get_pdf_text_and_tables(pdf_docs)
                    text_chunks = get_text_chunks(raw_text)
                    get_vector_store(text_chunks)
                    st.success("✅ PDF processed and FAISS index created!")

                    # Preview first table if available
                    if tables:
                        st.subheader("📊 Preview of First Extracted Table")
                        st.markdown(tables[0])
            else:
                st.warning("⚠️ Please upload at least one PDF file.")

    # Main area
    user_question = st.text_input("Ask a Question from the PDF Files")
    if user_question:
        user_input(user_question, model_choice, tables)

if __name__ == "__main__":
    main()
