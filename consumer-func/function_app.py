import logging
import os

import azure.functions as func
import requests
from azure.identity import DefaultAzureCredential
from azure.core.exceptions import ClientAuthenticationError

logger = logging.getLogger(__name__)

API_BASE_URL = os.environ["API_BASE_URL"]   # where the API lives
API_SCOPE = os.environ["API_SCOPE"]         # which API we want a token for

credential = DefaultAzureCredential()       # no secret anywhere!
app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.route(route="tasks", methods=["GET"])
def get_tasks(req: func.HttpRequest) -> func.HttpResponse:
    try:
        token = credential.get_token(API_SCOPE).token
        response = requests.get(
            f"{API_BASE_URL}/tasks",
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
    except ClientAuthenticationError:
        logger.exception("Could not get a token for the Task API")
        return func.HttpResponse("Upstream authentication failed", status_code=502)
    except requests.RequestException:
        logger.exception("Could not reach the Task API")
        return func.HttpResponse("Task API is unavailable", status_code=502)

    logger.info("Task API answered %s", response.status_code)
    return func.HttpResponse(
        response.text, status_code=response.status_code, mimetype="application/json"
    )