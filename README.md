# Private Data Redactor

A web app that finds personal information in documents and blacks it out before they are shared.

It detects names, emails, phone numbers, street addresses, postal codes, SINs and card numbers. You can paste text or upload a PDF, Word or text file.

Built with FastAPI, spaCy, React and TypeScript.

Built with FastAPI, spaCy, React and TypeScript.

Live demo: https://private-data-redactor.vercel.app


## Accuracy

Tested on 206 generated documents. An item only counts if all of it was blacked out.

| Type | Items | Caught | Rate |
|---|---|---|---|
| Address | 60 | 60 | 100.0% |
| Card | 20 | 20 | 100.0% |
| Email | 40 | 40 | 100.0% |
| Name | 160 | 134 | 83.8% |
| Phone | 60 | 60 | 100.0% |
| Postal Code | 40 | 40 | 100.0% |
| SIN | 40 | 40 | 100.0% |
| All | 420 | 394 | 93.8% |

There were no false alarms. The test documents use common Canadian formats, so results on real documents will likely be lower. Names are the hardest to detect.

To run the test, from the `backend` folder:

    .venv\Scripts\python evaluate.py

## Screenshots

![Redacted example](screenshots/home.png)