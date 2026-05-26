import re
import pdfplumber
import docx

def normalize_text(text: str) -> str:
    """Normalize text: drop unprintable characters and ensure UTF-8."""
    if not text:
        return ""
    # Remove unprintable characters except standard whitespace
    text = re.sub(r'[^\x20-\x7E\n\r\t\u4e00-\u9fa5\u3000-\u303F\uFF00-\uFFEF]', '', text)
    return text.strip()

def chunk_text_with_context(paragraphs: list, chunk_size: int = 500, min_length: int = 100):
    """
    Chunk paragraphs ensuring they don't exceed chunk_size and merge those under min_length.
    Maintains context for code blocks (basic heuristic).
    yields: dict with text, chunk_index, and page_num
    """
    chunks = []
    current_chunk = ""
    current_page = 1
    
    # Very basic implementation for demo purposes - refine as needed
    chunk_index = 0
    
    for i, p_info in enumerate(paragraphs):
        p_text = normalize_text(p_info.get('text', ''))
        page_num = p_info.get('page', current_page)
        
        if not p_text:
            continue
            
        current_page = page_num
        
        # Check if code block (triple backticks) - heuristic buff ±1 paragraph
        is_code_block = p_text.startswith('```')

        # Split large paragraphs
        if len(p_text) > chunk_size:
            sentences = re.split(r'([。！？.!?])', p_text)
            temp = ""
            for sentence in sentences:
                if len(temp) + len(sentence) > chunk_size:
                    if temp:
                        chunks.append({"text": temp.strip(), "chunk_index": chunk_index, "page_num": current_page})
                        chunk_index += 1
                        temp = ""
                temp += sentence
            if temp:
                if len(temp) < min_length and len(chunks) > 0:
                    chunks[-1]["text"] += " " + temp
                else:
                    chunks.append({"text": temp.strip(), "chunk_index": chunk_index, "page_num": current_page})
                    chunk_index += 1
            continue
            
        if len(current_chunk) + len(p_text) < chunk_size:
            current_chunk += ("\n" + p_text) if current_chunk else p_text
        else:
            if current_chunk:
                chunks.append({"text": current_chunk.strip(), "chunk_index": chunk_index, "page_num": current_page})
                chunk_index += 1
            current_chunk = p_text

    if current_chunk:
        if len(current_chunk) < min_length and len(chunks) > 0:
            chunks[-1]["text"] += "\n" + current_chunk.strip()
        else:
            chunks.append({"text": current_chunk.strip(), "chunk_index": chunk_index, "page_num": current_page})

    return chunks

def extract_from_txt(file_path: str):
    """Read text from .txt and .md files"""
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        text = f.read()
    paragraphs = text.split('\n\n')
    return [{"text": p, "page": 1} for p in paragraphs if p.strip()]

def extract_from_docx(file_path: str):
    """Read text from .docx file"""
    doc = docx.Document(file_path)
    paragraphs = []
    for p in doc.paragraphs:
        if p.text.strip():
            paragraphs.append({"text": p.text, "page": 1})
    return paragraphs

def extract_from_pdf(file_path: str, progress_callback=None):
    """Read text from .pdf using PyMuPDF, fallback to pdfplumber"""
    paragraphs = []
    
    try:
        # Import PyMuPDF lazily: some Docker base images cannot load its native library.
        # When that happens, pdfplumber below still gives us a working PDF text path.
        import fitz  # PyMuPDF

        doc = fitz.open(file_path)
        total_pages = len(doc)
        
        # Determine if fitz result is garbled/bad
        text_preview = doc[0].get_text() if total_pages > 0 else ""
        if "\ufffd" in text_preview:
            raise ValueError("Garbled text with PyMuPDF")

        for i, page in enumerate(doc):
            text = page.get_text()
            if text.strip():
                # Split by double newline for paragraphs
                for p in text.split('\n\n'):
                    if p.strip():
                        paragraphs.append({"text": p, "page": i + 1})
            
            # Pagination checkpointing every 50 pages
            if progress_callback and (i + 1) % 50 == 0:
                progress_callback(i + 1, total_pages)
                
    except Exception as e:
        # Fallback to pdfplumber
        paragraphs = []
        with pdfplumber.open(file_path) as pdf:
            total_pages = len(pdf.pages)
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text and text.strip():
                    for p in text.split('\n\n'):
                        if p.strip():
                            paragraphs.append({"text": p, "page": i + 1})
                            
                # Pagination checkpointing every 50 pages
                if progress_callback and (i + 1) % 50 == 0:
                    progress_callback(i + 1, total_pages)
                    
    return paragraphs
