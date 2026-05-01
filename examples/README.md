# Examples

`generate_blog_api.py` was produced by running:

```bash
python main.py "generate a blog post"
```

To run it:

```bash
pip install -r ../requirements.txt
export OPENAI_API_KEY=sk-...                 # any OpenAI-compatible key
# Optional — defaults to AIGateCloud:
# export OPENAI_BASE_URL=https://api.openai.com/v1
python generate_blog_api.py
```

Then:

```bash
curl -X POST http://localhost:8000/generate-blog \
     -H 'Content-Type: application/json' \
     -d '{"input":"why CRDTs matter for offline-first apps"}'
```

Get a free key + automatic multi-provider fallback at https://aigatecloud.com.
