import os
from dotenv import load_dotenv

load_dotenv()

def check_env():
    groq = os.getenv("GROQ_API_KEY")
    hf = os.getenv("HUGGINGFACE_API_KEY")
    
    print(f"GROQ_API_KEY present: {bool(groq)}")
    print(f"HUGGINGFACE_API_KEY present: {bool(hf)}")

if __name__ == "__main__":
    check_env()
