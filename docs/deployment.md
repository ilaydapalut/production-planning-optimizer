# Deployment guide

## Local Python
From the repository root:
```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open the local URL printed by Streamlit (normally http://localhost:8501).

## Docker
```bash
docker build -t production-planning-optimizer .
docker run --rm -p 127.0.0.1:8501:8501 production-planning-optimizer
```
Open http://localhost:8501. For internet-facing hosting, configure authentication, TLS, resource limits and appropriate data-handling policies through your host.

## Streamlit Community Cloud
1. Sign in at https://share.streamlit.io/ and authorize access to the repository.
2. Create an app using the GitHub repository `ilaydapalut/production-planning-optimizer`, branch `main`, entry point `app.py`.
3. Choose Python 3.11 if available and deploy.
4. Check application logs and validate the sample scenario, XLSX upload and report downloads.
5. Set access permissions according to the repository owner's preferences. Do not upload confidential factory data to a public demo.

A hosted URL is only confirmed after deployment succeeds. The GitHub repository is private unless its owner changes visibility.
