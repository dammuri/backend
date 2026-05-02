from fastapi import APIRouter
import smtplib

router = APIRouter()

@router.post("/")
def contact(email: str, message: str):
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login("your@email.com", "password")

    msg = f"From: {email}\n\n{message}"
    server.sendmail(email, "your@email.com", msg)
    server.quit()

    return {"msg": "sent"}