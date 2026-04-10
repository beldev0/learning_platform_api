from django.core.mail import send_mail
from .tokens import createInvitation

def send_invitation_mail(email, token):
    send_mail(
        'Test from Django',
        f'If you see this, it works! 🎉 this is your token {token} it expires in 15 minutes',
        'from15@gmail.com',
        [email],  # Send to yourself for testing
    )