"""The three code models: pinned revision, card prefixes, pooling and input limit (code-models/cards/).
Pure constants: imported by the embed script (code-models/.venv) and the wrapper (.venv-app)."""

MODELS = {
    "jinaai/jina-embeddings-v2-base-code": {
        "key": "jina-v2-base-code", "revision": "516f4baf13dec4ddddda8631e019b5737c8bc250", "backend": "fastembed",
        # card: no prefix in any usage example; fastembed: "Prefixes for queries/documents: not necessary"
        "query_prefix": "", "passage_prefix": "",
        "pooling": "mean",  # card: "Please apply mean pooling when integrating the model."
        "limit": 8192,  # card: "it supports **8192** sequence length"
    },
    "nomic-ai/CodeRankEmbed": {
        "key": "coderankembed", "revision": "3c4b60807d71f79b43f3c4363786d9493691f8b1", "backend": "transformers",
        "trust_remote_code": True,
        # card: queries = ['Represent this query for searching relevant code: Calculate the n-th factorial'];
        # codes have no prefix. config_sentence_transformers.json prompts: only "query".
        "query_prefix": "Represent this query for searching relevant code: ", "passage_prefix": "",
        "pooling": "cls",  # 1_Pooling/config.json: "pooling_mode_cls_token": true
        "limit": 8192,  # sentence_bert_config.json "max_seq_length": 8192; card: "8192 context length"
    },
    "jinaai/jina-code-embeddings-0.5b": {
        "key": "jina-code-0.5b", "revision": "4db235132dafbe56a8b9c5f59b59795ecf58a4a7", "backend": "transformers",
        "trust_remote_code": False,
        # card INSTRUCTION_CONFIG "nl2code"
        "query_prefix": "Find the most relevant code snippet given the following query:\n",
        "passage_prefix": "Candidate code snippet:\n",
        "pooling": "last",  # card: "Pooling Strategy | Last-token pooling"
        "limit": 32768,  # card: "Max Sequence Length | 32768"
    },
}
