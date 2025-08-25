# HeyGen Talking Photo — Streamlit Demo

A 1-file Streamlit app to generate a talking-photo video via HeyGen and preview/download it.

## Quick start

1) **Install**
```bash
pip install -r requirements.txt
```

2) **Add your API key**
- Copy `.streamlit/secrets.sample.toml` → `.streamlit/secrets.toml`
- Put your real key:
```toml
HEYGEN_API_KEY = "YOUR_REAL_API_KEY"
```

3) **Run**
```bash
streamlit run app.py
```

## Deploy

- **Streamlit Community Cloud**: push these files to GitHub, create a new app, and add `HEYGEN_API_KEY` in *Secrets*.
- Or run on any VM: `streamlit run app.py` behind Nginx/Cloudflare.

## Notes

- This demo uses polling. For production, consider webhooks + a database to store job status/results.
- Keep your API key server-side (never expose it to the browser). This app calls the HeyGen API from your server session only.
