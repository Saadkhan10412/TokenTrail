"""Standalone local AI-model catalogue seed utility for TokenTrail.

Seeds downloadable AI models and local runtime information only.
It does not create API hosting records or modify the database schema.

Run from backend:
    python scripts/seed_local_catalogue.py
    python scripts/seed_local_catalogue.py --apply

Default mode is dry-run. Applying requires typing APPLY.
"""

import argparse
import re
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import select

from app.database import SessionLocal
from app.models.content import (
    AIModel,
    ModelCapability,
    ModelHostingOption,
    ModelHostingPlatform,
    ModelProvider,
)


PROVIDERS = [
    ("Meta", "meta", "https://www.llama.com"),
    ("Google", "google", "https://ai.google.dev"),
    ("Microsoft", "microsoft", "https://www.microsoft.com/ai"),
    ("Alibaba", "alibaba", "https://www.alibabacloud.com"),
    ("DeepSeek", "deepseek", "https://www.deepseek.com"),
    ("Mistral AI", "mistral", "https://mistral.ai"),
    ("IBM", "ibm", "https://www.ibm.com/granite"),
    ("Cohere", "cohere", "https://cohere.com"),
    ("NVIDIA", "nvidia", "https://www.nvidia.com"),
    ("OpenAI", "openai", "https://openai.com"),
    ("OpenBMB", "openbmb", "https://www.openbmb.com"),
    ("Nomic", "nomic", "https://www.nomic.ai"),
    ("BAAI", "baai", "https://www.baai.ac.cn"),
    ("Moonshot AI", "moonshot-ai", "https://www.moonshot.ai"),
]

CAPABILITIES = [
    ("Chat & Conversation", "chat"),
    ("Reasoning", "reasoning"),
    ("Coding", "coding"),
    ("Automation & Agents", "automation"),
    ("Embeddings", "embeddings"),
    ("Vision & Image Understanding", "vision"),
    ("Document Processing", "document-processing"),
    ("Audio & Voice", "audio-voice"),
    ("Speech-to-Text", "speech-to-text"),
    ("Text-to-Speech", "text-to-speech"),
]

LOCAL_PLATFORMS = [
    ("Ollama", "ollama", "https://ollama.com", "https://github.com/ollama/ollama"),
    ("LM Studio", "lm-studio", "https://lmstudio.ai", "https://lmstudio.ai/docs"),
    ("llama.cpp", "llama-cpp", "https://github.com/ggerganov/llama.cpp", "https://github.com/ggerganov/llama.cpp"),
    ("Hugging Face Transformers", "hugging-face-transformers", "https://huggingface.co", "https://huggingface.co/docs/transformers"),
    ("vLLM", "vllm", "https://docs.vllm.ai", "https://docs.vllm.ai"),
]

SUPPORTED_MODEL_TYPES = {
    "language",
    "multimodal",
    "coding",
    "embedding",
    "reranking",
    "audio",
}


def model(
    name,
    slug,
    provider,
    model_type,
    description,
    website_url,
    documentation_url,
    capabilities,
    local_notes,
    huggingface_url,
    *,
    is_open_source=False,
    context_window=None,
    runtimes=None,
):
    if not runtimes:
        # Every model gets one known local-access route. Add other runtimes
        # explicitly per model only when compatibility is intended.
        runtimes = ("hugging-face-transformers",)
        local_notes = (
            "Available from the Hugging Face model repository for local use "
            "with Transformers. Check the repository for hardware requirements "
            "and compatible quantized formats."
        )

    return {
        "name": name,
        "slug": slug,
        "provider": provider,
        "model_type": model_type,
        "pricing_type": "local",
        "description": description,
        "website_url": website_url,
        "documentation_url": documentation_url,
        "capabilities": tuple(capabilities),
        "local_notes": local_notes,
        "huggingface_url": huggingface_url,
        "is_open_source": is_open_source,
        "context_window": context_window,
        "runtimes": runtimes,
    }


CATALOGUE = [
    model(
        "Llama 3.2 3B", "llama-3-2-3b",
        "meta", "language",
        "Compact Meta language model for chat and instruction tasks. Approx. 3B parameters; Q4 GGUF commonly needs roughly 3-4 GB RAM.",
        "https://www.llama.com", "https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct",
        ("chat",), "GGUF; Ollama, LM Studio, llama.cpp and Transformers. Approximately 3-4 GB RAM at Q4.", 
        "https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct",
        context_window=128000,
    ),
    model(
        "Llama 3.2 11B Vision", "llama-3-2-11b-vision",
        "meta", "multimodal",
        "Meta vision-language model for text and image understanding. Approx. 11B parameters; Q4 use typically needs 8-12 GB RAM or VRAM.",
        "https://www.llama.com", "https://huggingface.co/meta-llama/Llama-3.2-11B-Vision-Instruct",
        ("chat", "vision"), "GGUF availability varies; use Ollama, LM Studio or Transformers. Approximately 8-12 GB RAM/VRAM at 4-bit.",
        "https://huggingface.co/meta-llama/Llama-3.2-11B-Vision-Instruct",
        context_window=128000,
        runtimes=("ollama", "lm-studio", "hugging-face-transformers", "vllm"),
    ),
    model(
        "Gemma 3 4B", "gemma-3-4b",
        "google", "multimodal",
        "Google compact multimodal model for chat, coding help and image understanding. Approx. 4B parameters; Q4 use commonly needs 4-6 GB RAM.",
        "https://ai.google.dev/gemma", "https://huggingface.co/google/gemma-3-4b-it",
        ("chat", "coding", "vision"), "GGUF, Ollama, LM Studio, llama.cpp and Transformers; approximately 4-6 GB RAM at Q4.",
        "https://huggingface.co/google/gemma-3-4b-it",
        context_window=128000,
        runtimes=("ollama", "lm-studio", "llama-cpp", "hugging-face-transformers", "vllm"),
    ),
    model(
        "Gemma 3 12B", "gemma-3-12b",
        "google", "multimodal",
        "Google larger multimodal Gemma model for stronger chat and visual tasks. Approx. 12B parameters; Q4 use commonly needs 8-12 GB RAM.",
        "https://ai.google.dev/gemma", "https://huggingface.co/google/gemma-3-12b-it",
        ("chat", "coding", "vision"), "GGUF, Ollama, LM Studio, llama.cpp and Transformers; approximately 8-12 GB RAM at Q4.",
        "https://huggingface.co/google/gemma-3-12b-it",
        context_window=128000,
        runtimes=("ollama", "lm-studio", "llama-cpp", "hugging-face-transformers", "vllm"),
    ),
    model(
        "Phi-4 Mini", "phi-4-mini",
        "microsoft", "language",
        "Microsoft compact model for reasoning and instruction tasks. Approx. 3.8B parameters; Q4 use commonly needs 3-5 GB RAM.",
        "https://azure.microsoft.com/en-us/products/ai-model-catalog", "https://huggingface.co/microsoft/Phi-4-mini-instruct",
        ("chat", "reasoning"), "GGUF or Transformers through Ollama, LM Studio, llama.cpp or vLLM; approximately 3-5 GB RAM at Q4.",
        "https://huggingface.co/microsoft/Phi-4-mini-instruct",
        is_open_source=True,
        context_window=128000,
    ),
    model(
        "Phi-4 Multimodal", "phi-4-multimodal",
        "microsoft", "multimodal",
        "Microsoft multimodal model for speech, vision and text. Approx. 5.6B parameters; allow roughly 6-10 GB RAM or VRAM.",
        "https://azure.microsoft.com/en-us/products/ai-model-catalog", "https://huggingface.co/microsoft/Phi-4-multimodal-instruct",
        ("chat", "vision", "speech-to-text"), "Transformers, llama.cpp-compatible variants and vLLM; approximately 6-10 GB RAM/VRAM.",
        "https://huggingface.co/microsoft/Phi-4-multimodal-instruct",
        is_open_source=True,
        context_window=128000,
    ),
    model(
        "Qwen2.5 7B", "qwen2-5-7b",
        "alibaba", "language",
        "Alibaba general-purpose language model for chat and coding. Approx. 7B parameters; Q4 use commonly needs 5-8 GB RAM.",
        "https://qwen.ai", "https://huggingface.co/Qwen/Qwen2.5-7B-Instruct",
        ("chat", "coding", "reasoning"), "GGUF, Ollama, LM Studio, llama.cpp, Transformers and vLLM; approximately 5-8 GB RAM at Q4.",
        "https://huggingface.co/Qwen/Qwen2.5-7B-Instruct",
        is_open_source=True,
        context_window=128000,
    ),
    model(
        "Qwen2.5-Coder 7B", "qwen2-5-coder-7b",
        "alibaba", "coding",
        "Alibaba coding-oriented model for completion and software engineering. Approx. 7B parameters; Q4 use commonly needs 5-8 GB RAM.",
        "https://qwen.ai", "https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct",
        ("coding",), "GGUF, Ollama, LM Studio, llama.cpp, Transformers and vLLM; approximately 5-8 GB RAM at Q4.",
        "https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct",
        is_open_source=True,
        context_window=32768,
    ),
    model(
        "Qwen2.5-VL 7B", "qwen2-5-vl-7b",
        "alibaba", "multimodal",
        "Alibaba vision-language model for image and document understanding. Approx. 7B parameters; allow 6-10 GB RAM or VRAM.",
        "https://qwen.ai", "https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct",
        ("chat", "vision", "document-processing"), "Transformers and vLLM, with compatible GGUF variants; approximately 6-10 GB RAM/VRAM.",
        "https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct",
        is_open_source=True,
        context_window=128000,
    ),
    model(
        "DeepSeek-R1-Distill-Qwen-7B", "deepseek-r1-distill-qwen-7b",
        "deepseek", "coding",
        "DeepSeek distilled reasoning model based on Qwen. Approx. 7B parameters; Q4 use commonly needs 5-8 GB RAM.",
        "https://www.deepseek.com", "https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B",
        ("reasoning", "coding"), "GGUF, Ollama, LM Studio, llama.cpp, Transformers and vLLM; approximately 5-8 GB RAM at Q4.",
        "https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B",
        is_open_source=True,
        context_window=32768,
    ),
    model(
        "DeepSeek-Coder-V2-Lite", "deepseek-coder-v2-lite",
        "deepseek", "coding",
        "DeepSeek coding model with a lightweight mixture-of-experts variant. Approx. 16B total/2.4B active parameters; Q4 use needs roughly 10-14 GB RAM.",
        "https://github.com/deepseek-ai/DeepSeek-Coder-V2", "https://huggingface.co/deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct",
        ("coding",), "GGUF variants, Ollama, LM Studio, llama.cpp, Transformers and vLLM; approximately 10-14 GB RAM at Q4.",
        "https://huggingface.co/deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct",
        is_open_source=True,
        context_window=128000,
    ),
    model(
        "Mistral 7B Instruct v0.3", "mistral-7b-instruct-v0-3",
        "mistral", "language",
        "Mistral general-purpose instruction model. Approx. 7B parameters; Q4 use commonly needs 5-8 GB RAM.",
        "https://mistral.ai", "https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.3",
        ("chat", "coding"), "GGUF, Ollama, LM Studio, llama.cpp, Transformers and vLLM; approximately 5-8 GB RAM at Q4.",
        "https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.3",
        is_open_source=True,
        context_window=32768,
    ),
    model(
        "Pixtral 12B", "pixtral-12b",
        "mistral", "multimodal",
        "Mistral open-weight vision-language model for image and document understanding. Approx. 12B parameters; allow 8-12 GB RAM or VRAM.",
        "https://mistral.ai", "https://huggingface.co/mistralai/Pixtral-12B-2409",
        ("chat", "vision", "document-processing"), "Transformers and vLLM, with compatible GGUF variants; approximately 8-12 GB RAM/VRAM.",
        "https://huggingface.co/mistralai/Pixtral-12B-2409",
        is_open_source=True,
        context_window=128000,
    ),
    model(
        "Granite 3.2 8B", "granite-3-2-8b",
        "ibm", "language",
        "IBM instruction-tuned model for enterprise chat and reasoning. Approx. 8B parameters; Q4 use commonly needs 6-9 GB RAM.",
        "https://www.ibm.com/granite", "https://huggingface.co/ibm-granite/granite-3.2-8b-instruct",
        ("chat", "reasoning"), "GGUF, Ollama, LM Studio, llama.cpp, Transformers and vLLM; approximately 6-9 GB RAM at Q4.",
        "https://huggingface.co/ibm-granite/granite-3.2-8b-instruct",
        is_open_source=True,
        context_window=128000,
    ),
    model(
        "Granite Vision 3.2 2B", "granite-vision-3-2-2b",
        "ibm", "multimodal",
        "IBM compact vision-language model for document and image tasks. Approx. 2B parameters; allow 3-5 GB RAM or VRAM.",
        "https://www.ibm.com/granite", "https://huggingface.co/ibm-granite/granite-vision-3.2-2b",
        ("vision", "document-processing"), "Transformers and vLLM, with community GGUF variants possible; approximately 3-5 GB RAM/VRAM.",
        "https://huggingface.co/ibm-granite/granite-vision-3.2-2b",
        is_open_source=True,
        context_window=16384,
    ),
    model(
        "Command R7B", "command-r7b",
        "cohere", "language",
        "Cohere compact retrieval and RAG-oriented language model. Approx. 7B parameters; Q4 use commonly needs 5-8 GB RAM.",
        "https://cohere.com", "https://huggingface.co/CohereForAI/c4ai-command-r7b-12-2024",
        ("chat", "reasoning", "automation"), "GGUF or Transformers through Ollama, LM Studio, llama.cpp or vLLM; approximately 5-8 GB RAM at Q4.",
        "https://huggingface.co/CohereForAI/c4ai-command-r7b-12-2024",
        is_open_source=True,
        context_window=128000,
    ),
    model(
        "MiniCPM-V 2.6", "minicpm-v-2-6",
        "openbmb", "multimodal",
        "OpenBMB compact vision-language model for images and documents. Approx. 8B parameters; allow 6-10 GB RAM or VRAM.",
        "https://www.openbmb.com", "https://huggingface.co/openbmb/MiniCPM-V-2_6",
        ("chat", "vision", "document-processing"), "Transformers and vLLM; compatible quantized builds may reduce requirements to roughly 6-10 GB.",
        "https://huggingface.co/openbmb/MiniCPM-V-2_6",
        is_open_source=True,
        context_window=32768,
    ),
    model(
        "Nomic Embed Text v1.5", "nomic-embed-text-v1-5",
        "nomic", "embedding",
        "Nomic text embedding model for local semantic search and retrieval. Approx. 137M parameters; typically under 2 GB RAM.",
        "https://www.nomic.ai", "https://huggingface.co/nomic-ai/nomic-embed-text-v1.5",
        ("embeddings",), "Transformers, Ollama-compatible embedding use, llama.cpp-compatible builds and vLLM; approximately 1-2 GB RAM.",
        "https://huggingface.co/nomic-ai/nomic-embed-text-v1.5",
        is_open_source=True,
        context_window=8192,
    ),
    model(
        "bge-m3", "bge-m3",
        "baai", "embedding",
        "BAAI multilingual embedding and reranking model for local retrieval. Approx. 568M parameters; typically 2-4 GB RAM.",
        "https://www.baai.ac.cn", "https://huggingface.co/BAAI/bge-m3",
        ("embeddings",), "Transformers and vLLM; GGUF or ONNX community builds may be available. Approximately 2-4 GB RAM.",
        "https://huggingface.co/BAAI/bge-m3",
        is_open_source=True,
        context_window=8192,
    ),
    model(
        "Whisper Large V3 Turbo", "whisper-large-v3-turbo",
        "openai", "audio",
        "Open-weight speech recognition model distilled for faster transcription. Approx. 809M parameters; CPU use can require 2-4 GB RAM.",
        "https://huggingface.co/openai", "https://huggingface.co/openai/whisper-large-v3-turbo",
        ("audio-voice", "speech-to-text"), "Transformers, Whisper.cpp and compatible GGML/GGUF builds; approximately 2-4 GB RAM.",
        "https://huggingface.co/openai/whisper-large-v3-turbo",
        is_open_source=True,
    ),
    model(
        "Parakeet TDT 0.6B V2", "parakeet-tdt-0-6b-v2",
        "nvidia", "audio",
        "NVIDIA fast automatic speech recognition model for local transcription. Approx. 600M parameters; allow roughly 2-4 GB RAM or VRAM.",
        "https://www.nvidia.com", "https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2",
        ("audio-voice", "speech-to-text"), "NVIDIA NeMo and Transformers-compatible local runtimes; approximately 2-4 GB RAM/VRAM.",
        "https://huggingface.co/nvidia/parakeet-tdt-0.6b-v2",
        is_open_source=True,
    ),
]


def get_one(session, model_class, slug):
    return session.execute(
        select(model_class).where(model_class.slug == slug)
    ).scalar_one_or_none()


def normalize_name(value):
    return re.sub(r"[^a-z0-9]+", "", (value or "").lower())


def print_list(title, values):
    print(f"\n{title}: {len(values)}")
    for value in values:
        print(f"  - {value}")


def main():
    parser = argparse.ArgumentParser(
        description="Seed the TokenTrail local AI model catalogue."
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Insert new records after explicit confirmation.",
    )
    args = parser.parse_args()

    with SessionLocal() as session:
        provider_objects = {}
        capability_objects = {}
        platform_objects = {}
        new_providers = []
        new_capabilities = []
        new_platforms = []
        new_models = []
        existing_models = []
        missing_data = []

        all_providers = session.execute(select(ModelProvider)).scalars().all()
        providers_by_name = {}
        for provider in all_providers:
            providers_by_name.setdefault(normalize_name(provider.name), provider)

        for name, slug, website_url in PROVIDERS:
            existing = get_one(session, ModelProvider, slug)
            if existing is None:
                existing = providers_by_name.get(normalize_name(name))

            if existing:
                provider_objects[slug] = existing
            else:
                new_providers.append((name, slug, website_url))

        for name, slug in CAPABILITIES:
            existing = get_one(session, ModelCapability, slug)
            if existing:
                capability_objects[slug] = existing
            else:
                new_capabilities.append((name, slug))

        all_platforms = session.execute(select(ModelHostingPlatform)).scalars().all()
        platforms_by_slug = {platform.slug: platform for platform in all_platforms}
        platforms_by_name = {
            normalize_name(platform.name): platform
            for platform in all_platforms
        }

        for name, slug, website_url, documentation_url in LOCAL_PLATFORMS:
            existing = platforms_by_slug.get(slug)
            if existing is None:
                existing = platforms_by_name.get(normalize_name(name))

            if existing:
                platform_objects[slug] = existing
            else:
                new_platforms.append((name, slug, website_url, documentation_url))

        all_models = session.execute(select(AIModel)).scalars().all()
        models_by_name = {
            normalize_name(ai_model.name): ai_model
            for ai_model in all_models
        }

        for item in CATALOGUE:
            existing = get_one(session, AIModel, item["slug"])
            if existing is None:
                existing = models_by_name.get(normalize_name(item["name"]))

            if existing:
                existing_models.append(f"{item['name']} ({item['slug']})")
                continue

            if (
                item["provider"] not in provider_objects
                and not any(slug == item["provider"] for _, slug, _ in new_providers)
            ):
                missing_data.append(
                    f"{item['name']}: provider {item['provider']} not found"
                )

            for capability_slug in item["capabilities"]:
                if (
                    capability_slug not in capability_objects
                    and not any(slug == capability_slug for _, slug in new_capabilities)
                ):
                    missing_data.append(
                        f"{item['name']}: capability {capability_slug} not found"
                    )

            for platform_slug in item["runtimes"]:
                if (
                    platform_slug not in platform_objects
                    and not any(
                        slug == platform_slug
                        for _, slug, _, _ in new_platforms
                    )
                ):
                    missing_data.append(
                        f"{item['name']}: runtime platform {platform_slug} not found"
                    )

            if item["model_type"] not in SUPPORTED_MODEL_TYPES:
                missing_data.append(
                    f"{item['name']}: unsupported model type {item['model_type']}"
                )

            new_models.append(item)

        print("\nTokenTrail Local AI Model Catalogue")
        print("Mode:", "APPLY" if args.apply else "DRY-RUN")

        print_list(
            "New providers",
            [f"{name} ({slug})" for name, slug, _ in new_providers],
        )
        print_list(
            "New capabilities",
            [f"{name} ({slug})" for name, slug in new_capabilities],
        )
        print_list(
            "New local platforms",
            [f"{name} ({slug})" for name, slug, _, _ in new_platforms],
        )
        print_list(
            "New local models",
            [f"{item['name']} ({item['slug']})" for item in new_models],
        )
        print_list("Existing models skipped", existing_models)
        print_list("Missing or invalid references", missing_data)

        hosting_options_to_add = sum(
            len(item["runtimes"]) for item in new_models
        )

        print("\nSummary")
        print(f"  Providers to add: {len(new_providers)}")
        print(f"  Capabilities to add: {len(new_capabilities)}")
        print(f"  Local platforms to add: {len(new_platforms)}")
        print(f"  Local models to add: {len(new_models)}")
        print(f"  Hosting options to add: {hosting_options_to_add}")
        print(f"  Existing models skipped: {len(existing_models)}")

        if missing_data:
            print("\nCannot continue: fix the missing references above.")
            session.rollback()
            return

        if not args.apply:
            print("\nDry-run complete. No database changes were made.")
            session.rollback()
            return

        total = (
            len(new_providers)
            + len(new_capabilities)
            + len(new_platforms)
            + len(new_models)
            + hosting_options_to_add
        )

        print(f"\nThis will insert approximately {total} records.")

        if input("Type APPLY to confirm: ").strip() != "APPLY":
            print("Cancelled. No database changes were made.")
            session.rollback()
            return

        try:
            for name, slug, website_url in new_providers:
                record = ModelProvider(
                    name=name,
                    slug=slug,
                    website_url=website_url,
                )
                session.add(record)
                provider_objects[slug] = record

            session.flush()

            for name, slug in new_capabilities:
                record = ModelCapability(name=name, slug=slug)
                session.add(record)
                capability_objects[slug] = record

            session.flush()

            for name, slug, website_url, documentation_url in new_platforms:
                record = ModelHostingPlatform(
                    name=name,
                    slug=slug,
                    website_url=website_url,
                    documentation_url=documentation_url,
                )
                session.add(record)
                platform_objects[slug] = record

            session.flush()

            for item in new_models:
                provider = provider_objects.get(item["provider"])
                if provider is None:
                    provider = get_one(session, ModelProvider, item["provider"])
                if provider is None:
                    raise RuntimeError(
                        f"Provider {item['provider']} not found."
                    )

                record = AIModel(
                    provider_id=provider.id,
                    name=item["name"],
                    slug=item["slug"],
                    description=item["description"],
                    model_type=item["model_type"],
                    pricing_type=item["pricing_type"],
                    website_url=item["website_url"],
                    documentation_url=item["documentation_url"],
                    context_window=item["context_window"],
                    is_open_source=item["is_open_source"],
                    is_active=True,
                )

                for capability_slug in item["capabilities"]:
                    capability = capability_objects.get(capability_slug)
                    if capability is None:
                        capability = get_one(
                            session, ModelCapability, capability_slug
                        )
                    if capability is None:
                        raise RuntimeError(
                            f"Capability {capability_slug} not found."
                        )
                    record.capabilities.append(capability)

                session.add(record)
                session.flush()

                for platform_slug in item["runtimes"]:
                    platform = platform_objects.get(platform_slug)
                    if platform is None:
                        platform = get_one(
                            session,
                            ModelHostingPlatform,
                            platform_slug,
                        )
                    if platform is not None:
                        if platform_slug == "hugging-face-transformers":
                            model_identifier = re.sub(
                                r"^https?://huggingface\.co/",
                                "",
                                item["huggingface_url"].rstrip("/"),
                            )
                            endpoint_url = item["huggingface_url"]
                        else:
                            model_identifier = None
                            endpoint_url = None

                        pricing_url = None

                        record.hosting_options.append(
                            ModelHostingOption(
                                platform_id=platform.id,
                                access_type="local",
                                model_identifier=model_identifier,
                                endpoint_url=endpoint_url,
                                pricing_url=pricing_url,
                                is_available=True,
                                notes=item["local_notes"],
                            )
                        )

            session.commit()

            print("\nSeed completed successfully.")
            print(f"  Providers added: {len(new_providers)}")
            print(f"  Capabilities added: {len(new_capabilities)}")
            print(f"  Local platforms added: {len(new_platforms)}")
            print(f"  Local models added: {len(new_models)}")
            print(f"  Hosting options added: {hosting_options_to_add}")

        except Exception as error:
            session.rollback()
            print("\nDatabase operation failed. All changes were rolled back.")
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
