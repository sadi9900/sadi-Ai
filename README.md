# SADI AI — Version 1.0

A starter personal-assistant website built with Python and Streamlit.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run: `pip install -r requirements.txt`
4. Optional: set an API key as an environment variable named `OPENAI_API_KEY`.
5. Run: `streamlit run app.py`

Without an API key, the app runs in demo mode and the calculator still works.
To calculate, enter: `/calc (25*4)+10`

## Deploy for free with Streamlit Community Cloud
1. Create a GitHub account and a new public repository.
2. Upload `app.py` and `requirements.txt`.
3. Open https://share.streamlit.io/ and connect GitHub.
4. Choose the repository, branch `main`, and file `app.py`.
5. Deploy.

## Enable AI chat
An OpenAI API key is optional and may incur usage charges. Never put the key in `app.py`
or commit it to GitHub.
In Streamlit Community Cloud, open the app's Settings / Secrets and add:

OPENAI_API_KEY = "your_key_here"

Save and reboot the app. Keep the key private. API availability and pricing depend
on the provider and account; hosting may also have free-tier limits.

## Important
This is a starter MVP, not a production-grade service. Do not collect sensitive
personal information. Add authentication, rate limits, monitoring, and privacy
disclosures before opening it to large-scale public use.
