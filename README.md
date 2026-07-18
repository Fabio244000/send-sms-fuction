# TurfBook — SMS Notifier

Azure Function (Queue Storage trigger) that sends the SMS containing the
password-reset verification code. It is a standalone deployable unit,
independent from the `app-login-Azure` API: the API only publishes a message
to the queue (`RequestPasswordResetUseCase` via `AzureSmsQueue`), this
function consumes it and sends the SMS.

## Message contract

The function expects a JSON message on the queue with this shape (this is
exactly what `AzureSmsQueue.publish_verification_code` in `app-login-Azure`
publishes):

```json
{ "cellphone": "+51 987654321", "code": "123456" }
```

## Tech stack

- Python 3.12
- Azure Functions (Python v2 programming model, queue trigger)
- Azure Storage Queue (emulated locally with Azurite)
- Docker / Docker Compose

## Local development

### 1. Set up local settings

```bash
cp local.settings.json.example local.settings.json
```

### 2. Run with Docker Compose

```bash
docker compose up --build
```

This starts Azurite (local Azure Storage emulator: blob, queue, table) and
the function app, listening on the `sms-verification-codes` queue.

There is currently no real SMS gateway wired in — `_send_sms` in
`function_app.py` just logs the mocked send. Replace it with a real provider
(Twilio, Azure Communication Services, etc.) before going to production.

### 3. Send a test message

With the stack running, publish a message directly to the queue to verify
the trigger fires (requires the `azure-storage-queue` SDK or the Azure CLI
with the Azurite connection string from `local.settings.json.example`):

```bash
python3 - <<'EOF'
from azure.storage.queue import QueueClient

conn_str = (
    "DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;"
    "AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/"
    "K1SZFPTOtr/KBHBeksoGMGw==;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;"
)
client = QueueClient.from_connection_string(conn_str, "sms-verification-codes")
client.create_queue()
client.send_message('{"cellphone": "+51 987654321", "code": "123456"}')
EOF
```

Then check the logs:

```bash
docker compose logs -f sms-notifier
```

### Integrating with `app-login-Azure` locally

By default this repo runs its own isolated Azurite, separate from the one in
`app-login-Azure`. To test the full flow end-to-end (API publishes → this
function consumes), point `AzureWebJobsStorage` here at the same Azurite
instance the API uses instead (e.g. by joining both `docker-compose` projects
to a shared external Docker network and updating the connection string's
host), or run both stacks against a single shared Azurite container.

## Deploying to Azure

```bash
func azure functionapp publish <function-app-name>
```

Once deployed, point `AzureWebJobsStorage` at the real Azure Storage account
connection string (same one used by the API's `QUEUE_CONNECTION_STRING`),
and replace the mocked `_send_sms` with a real SMS provider integration.
