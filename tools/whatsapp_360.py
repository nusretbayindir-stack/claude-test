#!/usr/bin/env python3
"""
WhatsApp 360Dialog Tool - Stub implementation for outreach campaigns
Replace with actual 360Dialog API integration in production
"""

import json
import time
from typing import Dict, List
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class WhatsAppResult:
    """Result of WhatsApp send operation"""
    success: bool
    message_id: str
    recipient: str
    timestamp: str
    error: str = None


class WhatsApp360:
    """
    WhatsApp Business API via 360Dialog.

    STUB IMPLEMENTATION - Replace with actual 360Dialog API:
    https://docs.360dialog.com/
    """

    def __init__(self, config: Dict = None):
        """Initialize with 360Dialog config"""
        self.config = config or {
            "api_key": "***",
            "phone_number_id": "123456789",
            "business_account_id": "987654321"
        }

        self.rate_limit_delay = 2.0  # seconds between sends

    def send(
        self,
        to_phone: str,
        to_name: str,
        message: str,
        metadata: Dict = None
    ) -> WhatsAppResult:
        """
        Send a WhatsApp message to a single recipient.

        Args:
            to_phone: Recipient phone number (E.164 format: +905551234567)
            to_name: Recipient name
            message: Message text (max 4096 chars)
            metadata: Optional campaign metadata

        Returns:
            WhatsAppResult with send status
        """
        # STUB: Simulate WhatsApp send
        print(f"[STUB] Sending WhatsApp to {to_name} ({to_phone})")
        print(f"Message preview: {message[:100]}...")

        # Validate phone format
        if not to_phone.startswith("+"):
            return WhatsAppResult(
                success=False,
                message_id="",
                recipient=to_phone,
                timestamp=datetime.utcnow().isoformat() + "Z",
                error="Phone number must be in E.164 format (+country_code...)"
            )

        # Simulate API call
        time.sleep(0.5)

        # Generate mock message ID
        message_id = f"wamid.{int(time.time())}.{hash(to_phone)}"

        result = WhatsAppResult(
            success=True,
            message_id=message_id,
            recipient=to_phone,
            timestamp=datetime.utcnow().isoformat() + "Z"
        )

        # Respect rate limiting
        time.sleep(self.rate_limit_delay)

        return result

    def send_template(
        self,
        to_phone: str,
        to_name: str,
        template_name: str,
        template_vars: Dict,
        metadata: Dict = None
    ) -> WhatsAppResult:
        """
        Send pre-approved WhatsApp template message.

        Args:
            to_phone: Recipient phone
            to_name: Recipient name
            template_name: Approved template name
            template_vars: Variables to fill template
            metadata: Campaign metadata

        Returns:
            WhatsAppResult
        """
        # STUB: In production, use 360Dialog template API
        message = f"[Template: {template_name}] " + str(template_vars)

        return self.send(to_phone, to_name, message, metadata)

    def track_reply(self, message_id: str) -> Dict:
        """
        Check for reply to sent message (STUB).

        In production, integrate with 360Dialog webhooks.
        """
        # STUB: Return mock reply data
        return {
            "has_reply": False,
            "reply_text": None,
            "reply_timestamp": None
        }


def main():
    """CLI interface for WhatsApp sending"""
    import argparse

    parser = argparse.ArgumentParser(description="Send WhatsApp messages")
    parser.add_argument("--to-phone", required=True, help="Phone in E.164 format")
    parser.add_argument("--to-name", required=True)
    parser.add_argument("--message", required=True)
    parser.add_argument("--metadata", help="JSON metadata")

    args = parser.parse_args()

    metadata = json.loads(args.metadata) if args.metadata else None

    sender = WhatsApp360()
    result = sender.send(
        to_phone=args.to_phone,
        to_name=args.to_name,
        message=args.message,
        metadata=metadata
    )

    print(json.dumps(asdict(result), indent=2))

    return 0 if result.success else 1


if __name__ == "__main__":
    exit(main())
