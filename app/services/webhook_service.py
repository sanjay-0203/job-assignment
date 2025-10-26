from typing import List, Dict
import asyncio
import hmac
import hashlib
import aiohttp
from .models import WebhookRegistration
from .database import database
from .config import settings

class WebhookService:
    @staticmethod
    async def register_webhook(webhook: WebhookRegistration) -> str:
        # Store webhook registration in database
        webhook_id = str(uuid.uuid4())
        query = """
        INSERT INTO webhooks (id, url, events, secret)
        VALUES (:id, :url, :events, :secret)
        """
        await database.execute(
            query,
            values={
                "id": webhook_id,
                "url": webhook.url,
                "events": webhook.events,
                "secret": webhook.secret
            }
        )
        return webhook_id
    
    @staticmethod
    async def notify(event_type: str, payload: Dict):
        # Get all webhooks subscribed to this event
        query = """
        SELECT id, url, secret FROM webhooks
        WHERE :event = ANY(events)
        """
        webhooks = await database.fetch_all(query, values={"event": event_type})
        
        # Send notifications in parallel
        async def send_notification(webhook):
            try:
                # Create signature
                signature = hmac.new(
                    webhook["secret"].encode(),
                    payload.encode(),
                    hashlib.sha256
                ).hexdigest()
                
                # Send POST request
                async with aiohttp.ClientSession() as session:
                    await session.post(
                        webhook["url"],
                        json=payload,
                        headers={
                            "X-Webhook-Signature": signature,
                            "Content-Type": "application/json"
                        }
                    )
            except Exception as e:
                print(f"Failed to send webhook {webhook['id']}: {str(e)}")
        
        await asyncio.gather(*[
            send_notification(webhook) for webhook in webhooks
        ])