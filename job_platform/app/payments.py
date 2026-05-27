import stripe
from flask import current_app


def init_stripe(app=None):
    """Initialize stripe with the application config (call from app factory)."""
    if app is None:
        app = current_app._get_current_object()

    secret = app.config.get('STRIPE_SECRET_KEY')
    if secret:
        stripe.api_key = secret


def create_checkout_session(user_obj, job_id, success_url, cancel_url, *,
                            price_id_key='STRIPE_PRICE_ID',
                            price_cents_config_key='JOB_POST_PRICE_CENTS',
                            product_name='Job posting fee',
                            extra_metadata=None):
    """Create a Stripe Checkout Session.

    - `user_obj` can be an employer or seeker user object; its `id` will be
      included in metadata under either `employer_id` or `applicant_id` as
      appropriate in the calling code.
    - `price_id_key` and `price_cents_config_key` allow callers to specify
      which config values to use for price lookup.
    - `extra_metadata` is a dict of additional metadata to attach to the
      session (e.g. resume filename, cover letter snippet).
    """
    from flask import current_app

    init_stripe(current_app)

    # Try using a configured Price ID first
    price_id = current_app.config.get(price_id_key)

    if price_id:
        line_items = [{
            'price': price_id,
            'quantity': 1,
        }]
    else:
        # Fallback to price_data using cents configured in provided key
        cents = int(current_app.config.get(price_cents_config_key) or 5000)
        line_items = [{
            'price_data': {
                'currency': 'usd',
                'product_data': {'name': product_name},
                'unit_amount': cents,
            },
            'quantity': 1,
        }]

    metadata = {}
    if extra_metadata:
        for k, v in (extra_metadata.items()):
            # Ensure metadata values are strings
            try:
                metadata[k] = str(v)
            except Exception:
                metadata[k] = ''

    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        mode='payment',
        line_items=line_items,
        success_url=success_url,
        cancel_url=cancel_url,
        metadata=metadata
    )

    return session


def construct_event(payload, sig_header):
    """Construct a Stripe Event using webhook secret when available.

    Returns the event object or raises stripe.error.SignatureVerificationError
    """
    from flask import current_app

    init_stripe(current_app)

    webhook_secret = current_app.config.get('STRIPE_WEBHOOK_SECRET')
    if webhook_secret:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    else:
        # If no webhook secret configured, parse event directly (less safe)
        event = stripe.Event.construct_from(payload, stripe.api_key)

    return event
