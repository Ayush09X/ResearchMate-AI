"""Generate the 3 reproducible sample academic PDFs in sample_data/ using PyMuPDF."""

from pathlib import Path
import fitz  # PyMuPDF

PAPERS = {
    "paper_rag_2024.pdf": [
        (
            "Adaptive Hybrid Retrieval for Grounded Academic Question Answering\n"
            "Abstract\n"
            "Large language models frequently hallucinate when answering specialized scientific questions. "
            "We present Adaptive Hybrid Retrieval, a Retrieval-Augmented Generation (RAG) architecture "
            "designed for academic PDF analysis with strict page-level citations. Our objective is to "
            "maximize factual grounding and citation accuracy on CPU-constrained hardware. "
            "Problem Statement: Standard dense-only vector search often misses exact technical acronyms, "
            "dataset names, and mathematical symbols in research papers, while keyword search fails on "
            "paraphrased methodology questions."
        ),
        (
            "2. Methodology and Experimental Setup\n"
            "Our pipeline extracts page-numbered text using PyMuPDF and segments documents into overlapping chunks. "
            "We select 512-token chunks with 64-token overlap because 256-token chunks fragment multi-sentence proofs "
            "while 1024-token chunks dilute cosine similarity. "
            "Dense FAISS cosine rankings and sparse BM25Okapi rankings are merged via Reciprocal Rank Fusion (RRF) "
            "using smoothing constant k = 60. We compare all-MiniLM-L6-v2 (384-dim) and BAAI/bge-small-en-v1.5 (384-dim). "
            "Datasets: We evaluate our hybrid retrieval pipeline on two scientific QA benchmarks: SciFact (1,409 claims) "
            "and PubMedQA (1,000 expert-annotated biomedical questions). "
            "All indexing and retrieval benchmarks were executed on an 8-core CPU with 16 GB RAM and a single NVIDIA T4 GPU "
            "for baseline latency checks."
        ),
        (
            "3. Results and Analysis\n"
            "On SciFact, hybrid retrieval with cross-encoder reranking reached Precision@5 = 0.84 and MRR = 0.89, "
            "outperforming BM25 alone (MRR = 0.74) and dense-only retrieval (MRR = 0.81). "
            "On PubMedQA, BAAI/bge-small-en-v1.5 improved Recall@5 by 4.2% over all-MiniLM-L6-v2 at a cost of 11 ms "
            "additional query embedding latency. Prompting the generator to refuse unanswerable questions reduced "
            "unsupported claims from 18% to 3%."
        ),
        (
            "4. Limitations and Future Work\n"
            "Key limitations include degraded accuracy on multi-hop numerical tables and inability to process scanned "
            "image-only PDFs without an OCR preprocessing stage. Additionally, cross-encoder reranking increases "
            "CPU latency when top-K candidate pools exceed 20 passages. "
            "Future research possibilities include layout-aware table parsing, multilingual academic retrieval, "
            "and lightweight distilled rerankers."
        ),
    ],
    "paper_compression_2024.pdf": [
        (
            "Low-Rank Quantized Transformers for Edge Document Classification\n"
            "Abstract\n"
            "Deploying transformer models on consumer laptops and edge devices is constrained by memory and CPU latency. "
            "Our research objective is to compress encoder-based document classifiers without sacrificing macro-F1. "
            "Problem Statement: Full-precision BERT models require over 400 MB of RAM and exceed 120 ms per document on CPU."
        ),
        (
            "2. Methodology and Datasets\n"
            "We combine 4-bit weight quantization with Low-Rank Adaptation (LoRA, rank r = 8) fine-tuning. "
            "We compare DistilBERT (66M parameters) against TinyBERT (14.5M parameters) as student backbones. "
            "Experiments are conducted on AG News (120,000 training articles) and ArXiv-10 (30,000 computer science "
            "abstracts across 10 categories). Models are evaluated using macro-F1, peak RAM usage, and CPU latency."
        ),
        (
            "3. Experimental Results\n"
            "Our 4-bit quantized DistilBERT with rank-8 LoRA adapters achieved 91.4% macro-F1 on AG News with an "
            "average CPU inference latency of 18.2 ms per document. On ArXiv-10, it reached 88.7% macro-F1 while "
            "reducing memory footprint by 71% compared to FP32 BERT-base. TinyBERT ran faster (7.4 ms) but dropped "
            "to 84.1% macro-F1."
        ),
        (
            "4. Limitations and Future Research\n"
            "A primary limitation is that sequences exceeding 1024 tokens suffer quadratic attention memory growth, "
            "forcing truncation of tail sections. Quantization also introduces minor calibration drift on imbalanced classes. "
            "Future work will investigate sparse linear-attention blocks and hardware-aware mixed-precision kernels."
        ),
    ],
    "paper_clinical_nlp_2024.pdf": [
        (
            "Privacy-Preserving Named Entity Recognition in Clinical Notes\n"
            "Abstract\n"
            "This paper addresses the challenge of extracting clinical entities (problems, treatments, tests) from "
            "hospital notes while preventing training data memorization. "
            "Research Objective: Train a high-recall biomedical NER model with formal differential privacy guarantees."
        ),
        (
            "2. Methodology and Privacy Setup\n"
            "We compare a BiLSTM-CRF baseline against BioClinicalBERT on the i2b2-2010 clinical NER dataset. "
            "Models are trained using DP-SGD with gradient clipping norm C = 1.0 and a privacy budget of "
            "epsilon = 3.0, delta = 1e-5. Evaluation metrics include strict entity micro-F1 and canary exposure rate."
        ),
        (
            "3. Results\n"
            "At epsilon = 3.0 on i2b2-2010, BioClinicalBERT reaches 87.6% micro-F1 whereas BiLSTM-CRF reaches "
            "79.2% micro-F1. Canary memorization dropped to near-zero under DP-SGD compared to 14.3% exposure "
            "in non-private training."
        ),
        (
            "4. Limitations and Future Directions\n"
            "Limitations include reduced recall on rare disease abbreviations and noisy OCR text in legacy hospital records. "
            "Future work will explore synthetic EHR data augmentation and curated abbreviation normalization to improve "
            "recall on rare clinical entities."
        ),
    ],
}


def main() -> None:
    out_dir = Path(__file__).resolve().parents[1] / "sample_data"
    out_dir.mkdir(parents=True, exist_ok=True)
    for filename, pages in PAPERS.items():
        doc = fitz.open()
        for idx, text in enumerate(pages, start=1):
            page = doc.new_page()
            rect = fitz.Rect(50, 50, 545, 780)
            page.insert_textbox(rect, text, fontsize=11, fontname="helv")
            page.insert_text((50, 810), f"Page {idx}", fontsize=9, fontname="helv")
        doc.save(out_dir / filename)
        doc.close()
        print(f"Generated {out_dir / filename}")


if __name__ == "__main__":
    main()
