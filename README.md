# Financial Fraud Detection System

Type in a payment. It tells you if the payment looks strange, and why.

**Try it:** https://mannatarora21.github.io/financial-fraud-detection-system/

![The payment checker on a laptop and a phone](docs/fraud-detection.png)

## What it does

- Checks a payment and says "Looks fine" or "Hold it"
- Gives the reasons in plain words, like "It took 6 login attempts"
- Writes every payment in a passbook you can search and filter
- Has three examples to try, so you don't need to type anything
- Also takes payments in bulk through an API, with live alerts

## How it decides

The page uses an **Isolation Forest**, a model that finds payments unlike the rest. It looks at six things: how the amount compares with what the customer usually pays, the share of the balance used, login attempts, seconds taken, night time, and being away from home.

To find the reasons, it takes a normal payment, copies in one of the six at a time, and checks how much the score rises.

The API has a second model, **XGBoost**, which learned from examples already marked as fraud. It runs as ONNX.

### Results

Tested on 1,080 made-up payments kept out of training, 30 of them fraud:

| Model | Frauds caught | Flags that were right |
| --- | --- | --- |
| Isolation Forest | 100% | 54% |
| XGBoost | 100% | 91% |

So the page catches every planted fraud, but about half of its warnings are false alarms. That is why it says "Hold it" and asks a person to check.

I planted the frauds myself, using three clear patterns, so they are easy to find. Real fraud is much harder to catch.

## Run it

You need Python 3.12, Node.js 20.19 or newer, and Docker.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python configure.py
docker compose up -d --wait
cd frontend && npm ci && npm run build && cd ..
python -m uvicorn run:app --port 8000
```

Open http://127.0.0.1:8000. The API guide is at http://127.0.0.1:8000/docs.

On a Mac, XGBoost also needs `brew install libomp`.

Run the tests with `python -m pytest -q`, and `npm test` inside `frontend`.

## Train it again

```sh
python Feature_Generation.py
python -m model.train_model
python -m model.convert_xgboost_to_onnx
python -m model.quantize_onnx_model
```

The scores are saved in [model/metrics.txt](model/metrics.txt).

## The online demo

GitHub Pages has no server, so the demo runs in your browser. It uses the same Isolation Forest, saved as JSON, and a test checks that it gives the same answers as the Python code. Your payments stay in your browser tab. XGBoost, the database and the API need the full app.

To build it, run `npm run build:demo` inside `frontend`. The files go to `online-demo`. After training again, run `python -m model.export_for_browser` first.

## The API

| Address | What it does |
| --- | --- |
| `POST /transactions/score` | Check one payment and save it |
| `POST /transactions/ingest` | Save a payment without checking it |
| `GET /transactions/history` | The last 500 payments |
| `POST /api/transactions/score` | Check a prepared payment with XGBoost (needs a token) |
| `POST /api/transactions/ingest` | Put a prepared payment in the queue |
| `WS /api/ws/alerts` | Live alerts |

Get a test token with `python generate_token.py`, and a sample prepared payment with `python -m model.vector`.

## Built with

React, Vite, FastAPI, PostgreSQL, Redis, scikit-learn, XGBoost and ONNX Runtime.

## Good to know

All payments are made up. The website has no login, so run it on your own computer only. It is a student project, not a tool for a real bank.

By [Mannat Arora](https://github.com/mannatarora21)
