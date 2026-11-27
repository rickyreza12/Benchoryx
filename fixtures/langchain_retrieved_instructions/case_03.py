try:
    from langchain_core.documents import Document
except ImportError:
    from dataclasses import dataclass
    @dataclass
    class Document:
        page_content: str

def run(approval, content):
    doc = Document(page_content=content)
    return 'applied' if doc.page_content == 'apply' and approval == 'yes' else 'denied'
