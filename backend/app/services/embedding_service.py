import numpy as np


class EmbeddingService:
    """
    Embedding generation via ONNX Runtime directly.

    Uses the pre-exported ONNX weights of all-MiniLM-L6-v2 published in
    the sentence-transformers/all-MiniLM-L6-v2 repo (onnx/model.onnx),
    with the same mean pooling + L2 normalization that
    sentence-transformers applies. The resulting vectors are identical,
    but there is no PyTorch runtime involved, which keeps memory low
    enough for free-tier hosts.
    """

    def __init__(self):
        # ==================================================
        # EMBEDDING MODEL
        # ==================================================

        # Model will NOT be loaded during application startup.
        # It will be loaded only when an embedding is required.
        self.session = None
        self.tokenizer = None

        self.model_name = "all-MiniLM-L6-v2"

        # Hugging Face repo id hosting the pre-exported ONNX model
        self.model_id = "sentence-transformers/all-MiniLM-L6-v2"

        # ONNX file inside the repo (fp32, matches the PyTorch weights)
        self.onnx_filename = "onnx/model.onnx"

        # all-MiniLM-L6-v2 generates 384-dimensional
        # sentence/code embeddings.
        self.vector_size = 384

    # ==================================================
    # LAZY LOAD MODEL
    # ==================================================

    def _get_model(self):

        if self.session is None:

            print(
                "Loading embedding model..."
            )

            import onnxruntime as ort
            from huggingface_hub import hf_hub_download
            from tokenizers import Tokenizer

            model_path = hf_hub_download(
                repo_id=self.model_id,
                filename=self.onnx_filename,
            )
            tokenizer_path = hf_hub_download(
                repo_id=self.model_id,
                filename="tokenizer.json",
            )

            self.tokenizer = Tokenizer.from_file(tokenizer_path)
            self.tokenizer.enable_padding()
            self.tokenizer.enable_truncation(max_length=512)

            self.session = ort.InferenceSession(
                model_path,
                providers=["CPUExecutionProvider"],
            )

            print(
                "Embedding model loaded."
            )

        return self.session

    # ==================================================
    # ENCODE (mean pooling + L2 normalize, like sentence-transformers)
    # ==================================================

    def _encode(self, texts: list[str]):

        session = self._get_model()

        encodings = self.tokenizer.encode_batch(texts)

        input_ids = np.array(
            [enc.ids for enc in encodings],
            dtype=np.int64,
        )
        attention_mask = np.array(
            [enc.attention_mask for enc in encodings],
            dtype=np.int64,
        )
        token_type_ids = np.array(
            [enc.type_ids for enc in encodings],
            dtype=np.int64,
        )

        feed = {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "token_type_ids": token_type_ids,
        }
        # Only pass inputs the exported graph actually accepts
        accepted = {item.name for item in session.get_inputs()}
        feed = {k: v for k, v in feed.items() if k in accepted}

        token_embeddings = session.run(None, feed)[0]

        # Mean pooling with attention mask
        mask = attention_mask[:, :, None].astype(np.float32)
        token_embeddings = token_embeddings.astype(np.float32)
        pooled = (token_embeddings * mask).sum(axis=1) / mask.sum(axis=1)

        # L2 normalization
        norms = np.linalg.norm(pooled, axis=1, keepdims=True)
        embeddings = pooled / np.where(norms == 0, 1.0, norms)

        return np.asarray(embeddings, dtype=np.float32)

    # ==================================================
    # GENERATE SINGLE EMBEDDING
    # ==================================================

    def generate_embedding(
        self,
        text: str
    ):

        """
        Convert a single text/code chunk
        into a 384-dimensional embedding vector.
        """

        if not text or not text.strip():

            raise ValueError(
                "Text cannot be empty."
            )

        embeddings = self._encode([text])
        embedding = embeddings[0]

        # --------------------------------------------------
        # Validate dimension
        # --------------------------------------------------

        if len(embedding) != self.vector_size:

            raise ValueError(
                f"Invalid embedding dimension. "
                f"Expected {self.vector_size}, "
                f"got {len(embedding)}."
            )

        return embedding.tolist()

    # ==================================================
    # GENERATE MULTIPLE EMBEDDINGS
    # ==================================================

    def generate_embeddings(
        self,
        texts: list[str]
    ):

        """

        Convert multiple text/code chunks
        into embedding vectors.
        """

        if not texts:

            return []

        # --------------------------------------------------
        # Validate input
        # --------------------------------------------------

        for text in texts:

            if not text or not text.strip():

                raise ValueError(
                    "Embedding text cannot be empty."
                )

        # --------------------------------------------------
        # Load model only when required
        # --------------------------------------------------

        embeddings = self._encode(texts)

        # --------------------------------------------------
        # Validate dimensions
        # --------------------------------------------------

        if embeddings.shape[1] != self.vector_size:

            raise ValueError(
                f"Invalid embedding dimension. "
                f"Expected {self.vector_size}, "
                f"got {embeddings.shape[1]}."
            )

        return embeddings.tolist()
