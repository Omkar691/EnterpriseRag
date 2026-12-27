from bs4 import BeautifulSoup
import logfire 

def parse_html(file_path:str):
    """
    parse html content using beautiful soup .
    clean scripts,styles and extracts readable text for RAG.
    """

    with logfire.span ("HTML parsing", filename=file_path):
        try:
            with open (file_path,'r',encoding='utf-8',errors='ignore')as f:
                content = f.read()

            soup=BeautifulSoup(content,"html parser")

            #1. Remove junk (scripts,style,matadata)
            for junk in soup(["script","style","meta","nonscipt"]):
                junk.decompose()

            #2. Extract text
            text = soup.get_text(separator="\n")

            #3. clean whitespace (collapse multipele newlines)
            lines=(line.strip()for line in text.splitlines())
            chunks=(phrase.strip()for line in lines for phrase in line.split(" "))
            text_clean='\n'.join (chunk for chunk in chunks if chunk)
            return text_clean
        except Exception as e:
            logfire.error(f"HTML parse Failed: {e}")
            raise e