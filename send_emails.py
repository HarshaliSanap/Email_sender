import smtplib
import pandas as pd
import google.generativeai as genai
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import *

# ─────────────────────────────────────────
#   STEP 1: Generate Email with Gemini AI
# ─────────────────────────────────────────
def generate_email_body(name, company=""):
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-1.5-flash")

        prompt = f"""
        {EMAIL_BRIEF}
        
        Recipient Name: {name}
        Recipient Company: {company if company else "not specified"}
        Sender Name: {SENDER_NAME}
        
        Rules:
        - Start with Dear {name},
        - Write ONLY the email body
        - No subject line
        - Keep it under 150 words
        - End with: Warm regards, {SENDER_NAME}
        """

        response = model.generate_content(prompt)
        return response.text.strip()

    except Exception as e:
        print(f"   ⚠ AI failed, using default email. Error: {e}")
        return f"""Dear {name},

I hope this message finds you well.

My name is {SENDER_NAME}, and I am reaching out to share an exciting job opportunity with you.

We are currently hiring talented professionals to join our growing team. Based on your profile, we believe you could be a great fit for this role.

If you are interested, please reply to this email with your updated resume and we will get back to you with further details.

Looking forward to hearing from you!

Warm regards,
{SENDER_NAME}"""


# ─────────────────────────────────────────
#   STEP 2: Send Email via Gmail
# ─────────────────────────────────────────
def send_email(to_email, to_name, email_body):
    try:
        msg = MIMEMultipart()
        msg["From"] = f"{SENDER_NAME} <{GMAIL_ADDRESS}>"
        msg["To"] = to_email
        msg["Subject"] = EMAIL_SUBJECT

        msg.attach(MIMEText(email_body, "plain"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_ADDRESS, to_email, msg.as_string())

        return True
    except Exception as e:
        print(f"   ✗ Failed to send to {to_email}: {e}")
        return False


# ─────────────────────────────────────────
#   STEP 3: Read Excel & Send to All
# ─────────────────────────────────────────
def main():
    print("\n" + "="*50)
    print("   AI EMAIL SENDER — by Harshali Sanap")
    print("="*50)

    # Read Excel file
    try:
        df = pd.read_excel(EXCEL_FILE)
        df.columns = df.columns.str.lower().str.strip()
        print(f"\n✅ Excel loaded: {len(df)} emails found\n")
    except Exception as e:
        print(f"\n❌ Error reading Excel file: {e}")
        print("Make sure 'emails.xlsx' is in the same folder!")
        return

    # Check email column exists
    if "email" not in df.columns:
        print("❌ No 'email' column found in Excel!")
        print("Make sure your Excel has a column named 'email'")
        return

    # Filter valid emails
    df = df[df["email"].notna() & df["email"].str.contains("@")]
    print(f"📧 Valid emails: {len(df)}\n")
    print("-"*50)

    sent = 0
    failed = 0

    for index, row in df.iterrows():
        to_email = str(row["email"]).strip()
        to_name  = str(row.get("name", "there")).strip() if "name" in df.columns else "there"
        company  = str(row.get("company", "")).strip() if "company" in df.columns else ""

        print(f"\n📨 Sending to: {to_email} ({to_name})")

        # Generate AI email
        print("   🤖 Generating email with AI...")
        body = generate_email_body(to_name, company)

        # Send email
        print("   📤 Sending...")
        success = send_email(to_email, to_name, body)

        if success:
            sent += 1
            print(f"   ✅ Sent successfully!")
        else:
            failed += 1

        # Delay to avoid spam
        if index < len(df) - 1:
            print(f"   ⏳ Waiting {DELAY_BETWEEN_EMAILS} seconds...")
            time.sleep(DELAY_BETWEEN_EMAILS)

    # Final report
    print("\n" + "="*50)
    print(f"   ✅ DONE! Sent: {sent}  ❌ Failed: {failed}  📧 Total: {len(df)}")
    print("="*50 + "\n")


if __name__ == "__main__":
    main()
