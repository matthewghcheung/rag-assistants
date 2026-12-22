# RAG Insight Assistants

Three AI assistants built on one retrieval-augmented generation (RAG) engine. Each assistant answers questions **only from its own documents** and cites the passages it used.

| Assistant | Use case | Linked experience |
|---|---|---|
| Telco retention copilot | Helps a call-centre agent find the right plan, policy and save offer during a live call | True Digital Group: CRM, loyalty and churn analytics for a 50M-subscriber telco |
| Shopper & category insight assistant | Answers brand-manager questions from shopper and category insight briefs | Kantar Worldpanel: 16 years of consumer and shopper insights for FMCG brands |
| FMCG annual-report analyst | Compares FMCG companies' annual reports on growth, pricing and portfolio | Pricing, promotion and revenue growth work with Coca-Cola, PepsiCo, Unilever and Nestlé |

It pairs with my [telco churn model](https://github.com/YOUR-USERNAME/telco-churn): the churn score decides *who* to call, and the retention copilot helps the agent decide *what* to offer.

## How it works

1. **Load:** Markdown, text and PDF documents (built-in, or uploaded in the app).
2. **Chunk:** split into overlapping passages of about 900 characters.
3. **Retrieve:** a TF-IDF index finds the passages most relevant to the question.
4. **Generate:** Claude (Anthropic API) answers using only those passages, with citations like [1], and says so when the answer isn't in the documents.

Without an API key, the app still runs and shows the retrieved passages.

## Data

- Telco documents describe **Nimbus Telecom, a fictional company** made up for this demo.
- Shopper briefs are **synthetic demo documents**; brands and numbers are illustrative, not real market data.
- Annual reports are not stored here. Upload the PDFs in the app.

## Run it

```
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your-key
streamlit run app.py
```

To deploy free on Streamlit Community Cloud, connect this repo and add `ANTHROPIC_API_KEY` under the app's Secrets.

## Possible next steps

Semantic search with embeddings, a reranker, and an evaluation set to score answer accuracy.

Author: Matthew Cheung
