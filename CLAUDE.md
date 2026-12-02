# Crack Me Up

Run: `AWS_PROFILE=ll-demo AWS_REGION=eu-west-2 uv run server.py`, then open http://localhost:8000 in Chrome.
No tests; smoke test by POSTing `{"frames": [<jpeg data URL>], "history": []}` to `/turn`.
