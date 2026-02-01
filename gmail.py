import os
import re
from pathlib import Path
from dotenv import load_dotenv
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

load_dotenv()

# Setup
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "agent@local")
os.makedirs("sent_emails", exist_ok=True)

def parse_email_request(text):
    """Extract to/subject/body from natural language."""
    text = text.lower()
    
    # Extract email
    email_match = re.search(r'to[:\s]+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', text)
    to = email_match.group(1) if email_match else None
    
    # Extract subject
    subject_match = re.search(r'(subject|title)[:\s]*"([^"]+)"|([a-zA-Z0-9\s]+?)(?=\.|!|\n|$)', text)
    subject = (subject_match.group(2) or subject_match.group(3)).strip() if subject_match else "No Subject"
    
    # Body is rest after email/subject
    body = re.sub(r'.*?(to[:\s].*?subject.*?|subject.*?)(.*)', r'\2', text, flags=re.DOTALL | re.IGNORECASE).strip()
    
    return to, subject, body or "No body provided"

def save_email(to, subject, body):
    """Save formatted email to file (UTF-8 + emojis)."""
    filename = Path(f"sent_emails/{subject.replace(' ', '_')[:30]}_{len(list(Path('sent_emails').glob('*.eml')))+1}.eml")
    
    content = f"""From: {SENDER_EMAIL}
To: {to}
Subject: {subject}
Date: {os.popen('date').read().strip()}

{body}

---
✅ Saved by Local Agent
📁 File: {filename}
👤 Sender: {SENDER_EMAIL}
"""
    
    filename.write_text(content, encoding='utf-8')
    return f"[SENT] EMAIL SAVED!\nFrom: {SENDER_EMAIL}\nTo: {to}\nFile: {filename}"
def agent_chat(user_input):
    """Fully automatic email agent—no manual confirmation needed."""
    user_input = user_input.strip()
    
    if any(word in user_input.lower() for word in ["help", "?", "how"]):
        return """Email Agent:
• "send email to test@example.com 'Subject' 'Body'" → Auto-saves!
• Files in sent_emails/ (.eml format)"""
    
    if "send email" not in user_input.lower():
        return "Use: send email to ... 'subject' 'body'"
    
    to, subject, body = parse_email_request(user_input)
    
    if not to:
        return "❌ Need 'to:email@example.com'"
    
    # AUTO-SEND (no confirmation needed!)
    result = save_email(to, subject, body)
    return result

if __name__ == "__main__":
    print("🚀 FREE Local Email Agent (No LLM/No Billing)")
    print(f"👤 Sender: {SENDER_EMAIL}")
    print("📂 Emails → sent_emails/\n")
    
    while True:
            user_input = input("You: ").strip()
            if user_input.lower() in ["exit", "quit", "bye"]:
                print("👋 Goodbye!")
                break
            
            response = agent_chat(user_input)
            print(f"\nAgent: {response}\n{'='*60}")