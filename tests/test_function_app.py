import json

import azure.functions as func

from function_app import sms_verification_sender


def _queue_message(cellphone: str, code: str) -> func.QueueMessage:
    body = json.dumps({'cellphone': cellphone, 'code': code}).encode('utf-8')
    return func.QueueMessage(body=body)


def test_logs_the_mocked_sms_send(caplog):
    message = _queue_message('+51 987654321', '123456')

    with caplog.at_level('INFO'):
        sms_verification_sender(message)

    assert '+51 987654321' in caplog.text
    assert '123456' in caplog.text
