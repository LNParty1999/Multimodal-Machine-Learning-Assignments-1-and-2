"""下载运行所需模型，不下载论文或图片库。"""
from pathlib import Path
from huggingface_hub import snapshot_download

base = Path(__file__).resolve().parent / "models"
models = [
    ("minilm", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
     "e8f8c211226b894fcb81acc59f3b34ba3efd5f42",
     "model.safetensors tokenizer.json sentencepiece.bpe.model config.json config_sentence_transformers.json modules.json sentence_bert_config.json special_tokens_map.json tokenizer_config.json 1_Pooling/config.json"),
    ("clip-base", "openai/clip-vit-base-patch32", "main",
     "config.json merges.txt preprocessor_config.json pytorch_model.bin special_tokens_map.json tokenizer_config.json vocab.json"),
    ("zh-en", "Helsinki-NLP/opus-mt-zh-en", "cf109095479db38d6df799875e34039d4938aaa6",
     "config.json generation_config.json source.spm target.spm tokenizer_config.json vocab.json pytorch_model.bin"),
]

if __name__ == "__main__":
    for directory, repo, revision, files in models:
        print("下载模型", repo)
        snapshot_download(repo, revision=revision, allow_patterns=files.split(),
                          local_dir=base / directory, max_workers=3)
        for file in files.split():
            if not (base / directory / file).is_file():
                raise FileNotFoundError(file)
