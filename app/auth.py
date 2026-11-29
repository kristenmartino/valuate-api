"""Fail-closed owner credential checks for saved corrections and administration.

The public frontend never supplies this credential on a visitor's behalf.
Trusted maintainers call the backend with their bearer credential explicitly.
This shared-owner scheme does not record an individual reviewer identity.
"""

from __future__ import annotations

import hmac
import os
from typing import Optional

from fastapi import Header, HTTPException


def require_override_auth(authorization: Optional[str] = Header(None)) -> None:
    """Require a configured owner credential, including in local development."""
    expected = os.environ.get("VALUATE_OVERRIDE_TOKEN")
    if (
        not expected
        or not expected.strip()
        or not authorization
        or not hmac.compare_digest(
            authorization.encode("utf-8"), f"Bearer {expected}".encode("utf-8")
        )
    ):
        raise HTTPException(status_code=401, detail="Unauthorized")


def require_admin_auth(authorization: Optional[str] = Header(None)) -> None:
    """Administrative publication/import routes always require a configured token.

    The public frontend never injects this credential onto admin routes.
    """
    expected = os.environ.get("VALUATE_OVERRIDE_TOKEN")
    if (
        not expected
        or not expected.strip()
        or not authorization
        or not hmac.compare_digest(
            authorization.encode("utf-8"), ("Bearer " + expected).encode("utf-8")
        )
    ):
        raise HTTPException(
            status_code=401, detail="Administrator authorization required"
        )
