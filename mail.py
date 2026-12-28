import os
from dotenv import load_dotenv
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException
import os

load_dotenv()

api_key = os.getenv("BREVO_API_KEY")

print("BREVO KEY EXISTS:", bool(api_key))
print("BREVO KEY LENGTH:", len(api_key) if api_key else 0)
print("BREVO KEY PREFIX:", api_key[:10] if api_key else "NONE")

load_dotenv()

configuration = sib_api_v3_sdk.Configuration()
configuration.api_key["api-key"] = os.getenv("BREVO_API_KEY")

api_instance = sib_api_v3_sdk.TransactionalEmailsApi(
    sib_api_v3_sdk.ApiClient(configuration)
)


def send_otp(receiver_email, otp):

    email = sib_api_v3_sdk.SendSmtpEmail(
        sender={
            "name": os.getenv("SENDER_NAME"),
            "email": os.getenv("SENDER_EMAIL")
        },
        to=[
            {
                "email": receiver_email
            }
        ],
        subject="Your RailSahay OTP",
        html_content=f"""
        <h2>Your OTP is {otp}</h2>
        <p>This OTP will expire in 5 minutes.</p>
        """
    )

    try:
        api_instance.send_transac_email(email)
        print("OTP email sent successfully")

    except ApiException as e:
        print("Brevo error:", e)
def send_found_object_email(receiver_email, user_name, object_name, station_name):
    email = sib_api_v3_sdk.SendSmtpEmail(
        sender={
            "name": os.getenv("SENDER_NAME"),
            "email": os.getenv("SENDER_EMAIL")
        },
        to=[
            {
                "email": receiver_email
            }
        ],
        subject="Your lost object has been found — RailSahay",
        html_content=f"""
        <h2>Hello {user_name},</h2>

        <p>Good news! Your reported object has been found.</p>

        <p>
            <strong>Object:</strong> {object_name}
        </p>

        <p>
            You can visit the following RPF station to collect your object:
        </p>

        <h3>{station_name}</h3>

        <p>
            Please carry a valid ID when visiting the station.
        </p>

        <p>
            Regards,<br>
            RailSahay
        </p>
        """
    )

    try:
        api_instance.send_transac_email(email)
        print("Found-object email sent successfully")
        return True

    except ApiException as e:
        print("Brevo error:", e)
        return False
def send_not_found_email(receiver_email, user_name, object_name):
    email = sib_api_v3_sdk.SendSmtpEmail(
        sender={
            "name": os.getenv("SENDER_NAME"),
            "email": os.getenv("SENDER_EMAIL")
        },
        to=[
            {
                "email": receiver_email
            }
        ],
        subject="Update regarding your lost object — RailSahay",
        html_content=f"""
        <h2>Hello {user_name},</h2>

        <p>
            We are sorry to inform you that we were unable to find
            your reported object.
        </p>

        <p>
            <strong>Object:</strong> {object_name}
        </p>

        <p>
            We searched based on the details provided in your report,
            but unfortunately could not locate your object.
        </p>

        <p>
            If you have any additional information that may help us
            locate your object, please contact RailSahay and provide
            the updated details.
        </p>

        <p>
            We apologize for the inconvenience and regret that we
            could not locate your object at this time.
        </p>

        <p>
            Regards,<br>
            RailSahay
        </p>
        """
    )

    try:
        api_instance.send_transac_email(email)
        print("Not-found email sent successfully")
        return True

    except ApiException as e:
        print("Brevo error:", e)
        return False
