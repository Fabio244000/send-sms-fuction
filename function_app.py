import json
import logging

import azure.functions as func

app = func.FunctionApp()


@app.function_name(name='sms_verification_sender')
@app.queue_trigger(
    arg_name='msg',
    queue_name='%SMS_QUEUE_NAME%',
    connection='AzureWebJobsStorage',
)
def sms_verification_sender(msg: func.QueueMessage) -> None:
    payload = json.loads(msg.get_body().decode('utf-8'))
    _send_sms(cellphone=payload['cellphone'], code=payload['code'])


def _send_sms(cellphone: str, code: str) -> None:
    # TODO: replace with a real SMS gateway (Twilio, Azure Communication
    # Services, etc.) once this function is deployed to Azure for real.
    logging.info('[SMS MOCK] to %s: your verification code is %s', cellphone, code)
