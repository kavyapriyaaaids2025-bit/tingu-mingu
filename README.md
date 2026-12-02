# Tingu Mingu – Text-Only Professional Edition (Free Demo OTP)

This edition intentionally contains no food photos or image placeholders. It uses a clean, professional text-first layout and includes a **free on-screen demo OTP** for project demonstrations.

## Run locally (Windows / VS Code)

Open the folder containing `app.py` in VS Code, then run:

```powershell
py -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Demo OTP

At checkout, choose **Online payment (demo)**. The website generates a random six-digit code and displays it on the verification page. Enter that code to complete the order flow. The code expires after five minutes and allows up to five attempts.

**This is not real phone verification:** no SMS is sent, no Twilio account or upgrade is needed, and the code is displayed on the page for demonstration. The online-payment option also does not collect money; connect a payment gateway before taking real payments. Cash on Delivery remains available.

## Included features

- Text-only professional restaurant and menu cards (no mismatched or broken food images).
- Restaurants include Burger King, Domino's Pizza and Dindigul Thalappakatti.
- Restaurant menus, search/filter, cart, quantity updates and totals.
- Checkout, Cash on Delivery, demo OTP, order confirmation, order lookup and admin orders page.

## Before public production use

Configure a strong `SECRET_KEY`, protect the admin page, use a persistent database, add privacy/terms/refund policies, and integrate real SMS verification and a payment gateway if those are required.

Menu dietary labels have been fixed: the Veg/Non-veg marker now stays horizontally beside its label on every dish card.
