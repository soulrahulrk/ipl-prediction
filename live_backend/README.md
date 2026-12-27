# ipl-prediction live backend

[Open the hosted workflow](https://rahul-live-tools.vercel.app/ipl/) · [Shared release source](https://github.com/soulrahulrk/rahul-live-tools) · [API details and tests](https://github.com/soulrahulrk/rahul-live-tools/blob/main/API.md)

This directory packages the ipl route from the shared Python backend as an independent service. The public deployment runs the shared handler. The original application and its standalone examples are preserved separately.

Run from this directory with Python 3.13. Use `python -m unittest discover` for local tests and `python server.py` to start a loopback server on port 8765. Send JSON to `POST /api/index` on that server. The optional Vercel project root for a standalone API is this directory.

```json
{
  "app": "ipl",
  "over": 10,
  "runs": 85,
  "wickets": 3
}
```

This endpoint processes inputs in memory. No database or external API key is required.

This product uses [Cricsheet data](https://cricsheet.org/) under the [Open Data Commons Attribution License](https://opendatacommons.org/licenses/by/1-0/). See the [held-out measurements and split](https://github.com/soulrahulrk/rahul-live-tools/blob/main/EVALUATION.md#innings).

Over-specific ranges use rolling errors from 2022–24. On held-out innings, 1,701 of 2,096 eligible states landed inside their range. Inputs outside historical score or wicket bounds receive a warning.
