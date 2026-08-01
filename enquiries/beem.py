import logging
import re
from typing import Iterable

import requests
from django.conf import settings
from requests.auth import HTTPBasicAuth


logger = logging.getLogger(__name__)


class BeemSMSException(RuntimeError):
    pass


def normalize_sms_phone(phone):
    digits = re.sub(
        r"\D",
        "",
        str(phone or ""),
    )

    if digits.startswith("0") and len(digits) == 10:
        digits = f"255{digits[1:]}"

    elif digits.startswith("7") and len(digits) == 9:
        digits = f"255{digits}"

    if not digits:
        raise BeemSMSException(
            "An SMS recipient phone number is empty."
        )

    if len(digits) < 8 or len(digits) > 15:
        raise BeemSMSException(
            f"Invalid SMS recipient number: {phone}"
        )

    return digits


def _get_credentials():
    api_key = str(
        getattr(
            settings,
            "BEEM_API_KEY",
            "",
        )
        or ""
    ).strip()

    secret_key = str(
        getattr(
            settings,
            "BEEM_SECRET_KEY",
            "",
        )
        or ""
    ).strip()

    if not api_key or not secret_key:
        raise BeemSMSException(
            "Beem API credentials have not been configured."
        )

    return api_key, secret_key


def _auth():
    api_key, secret_key = _get_credentials()

    return HTTPBasicAuth(
        api_key,
        secret_key,
    )


def _response_data(response):
    try:
        return response.json()
    except ValueError:
        return {
            "text": response.text,
        }


def send_sms_batch(
    recipients: Iterable[str],
    message: str,
    source_addr: str | None = None,
):
    cleaned_message = str(message or "").strip()

    if not cleaned_message:
        raise BeemSMSException(
            "The SMS message is empty."
        )

    normalized_recipients = []

    for index, phone in enumerate(
        recipients,
        start=1,
    ):
        normalized_recipients.append(
            {
                "recipient_id": str(index),
                "dest_addr": normalize_sms_phone(phone),
            }
        )

    if not normalized_recipients:
        raise BeemSMSException(
            "No SMS recipients were supplied."
        )

    sender_id = (
        source_addr
        or getattr(
            settings,
            "BEEM_SENDER_ID",
            "WORLDLINK",
        )
    )

    payload = {
        "source_addr": sender_id,
        "encoding": 0,
        "message": cleaned_message,
        "recipients": normalized_recipients,
    }

    url = getattr(
        settings,
        "BEEM_API_URL_SEND",
        "https://apisms.beem.africa/v1/send",
    )

    timeout = getattr(
        settings,
        "BEEM_REQUEST_TIMEOUT",
        20,
    )

    try:
        response = requests.post(
            url,
            json=payload,
            auth=_auth(),
            timeout=timeout,
        )
    except requests.RequestException as exc:
        raise BeemSMSException(
            f"Could not connect to Beem Africa: {exc}"
        ) from exc

    data = _response_data(response)

    logger.info(
        "Beem SMS response: status=%s recipients=%s response=%s",
        response.status_code,
        len(normalized_recipients),
        data,
    )

    if not response.ok:
        raise BeemSMSException(
            f"Beem returned HTTP {response.status_code}: {data}"
        )

    if data.get("successful") is False:
        raise BeemSMSException(
            f"Beem did not accept the SMS: {data}"
        )

    return {
        "status_code": response.status_code,
        "json": data,
    }


def send_sms(
    phone: str,
    message: str,
    source_addr: str | None = None,
):
    return send_sms_batch(
        recipients=[phone],
        message=message,
        source_addr=source_addr,
    )


def check_balance():
    url = getattr(
        settings,
        "BEEM_BALANCE_URL",
        "https://apisms.beem.africa/public/v1/vendors/balance",
    )

    timeout = getattr(
        settings,
        "BEEM_REQUEST_TIMEOUT",
        20,
    )

    try:
        response = requests.get(
            url,
            auth=_auth(),
            timeout=timeout,
        )
    except requests.RequestException as exc:
        raise BeemSMSException(
            f"Could not retrieve the Beem balance: {exc}"
        ) from exc

    data = _response_data(response)

    if not response.ok:
        raise BeemSMSException(
            f"Beem returned HTTP {response.status_code}: {data}"
        )

    return {
        "status_code": response.status_code,
        "json": data,
    }


def get_delivery_report(
    dest_addr: str,
    request_id: str,
):
    url = getattr(
        settings,
        "BEEM_DLR_URL",
        "https://dlrapi.beem.africa/public/v1/delivery-reports",
    )

    timeout = getattr(
        settings,
        "BEEM_REQUEST_TIMEOUT",
        20,
    )

    params = {
        "dest_addr": normalize_sms_phone(
            dest_addr
        ),
        "request_id": request_id,
    }

    try:
        response = requests.get(
            url,
            params=params,
            auth=_auth(),
            timeout=timeout,
        )
    except requests.RequestException as exc:
        raise BeemSMSException(
            f"Could not retrieve the delivery report: {exc}"
        ) from exc

    data = _response_data(response)

    if not response.ok:
        raise BeemSMSException(
            f"Beem returned HTTP {response.status_code}: {data}"
        )

    return {
        "status_code": response.status_code,
        "json": data,
    }