
"""Standalone AI-model directory seed utility for TokenTrail.

Seeds model information only. Does not create API hosting records
or modify the database schema.

Run from backend:
    python scripts/seed_catalogue.py
    python scripts/seed_catalogue.py --apply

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
    ModelProvider,
)


PROVIDERS = [
    ("Alibaba Cloud", "alibaba", "https://www.alibabacloud.com"),
    ("Anthropic", "anthropic", "https://www.anthropic.com"),
    ("DeepSeek", "deepseek", "https://www.deepseek.com"),
    ("ElevenLabs", "elevenlabs", "https://elevenlabs.io"),
    ("Google", "google", "https://ai.google.dev"),
    ("Meta", "meta", "https://www.llama.com"),
    ("Microsoft", "microsoft", "https://azure.microsoft.com/en-us/products/ai-services"),
    ("Midjourney", "midjourney", "https://www.midjourney.com"),
    ("Mistral AI", "mistral", "https://mistral.ai"),
    ("NVIDIA", "nvidia", "https://www.nvidia.com"),
    ("OpenAI", "openai", "https://openai.com"),
    ("Perplexity", "perplexity", "https://www.perplexity.ai"),
    ("Runway", "runway", "https://runwayml.com"),
    ("Stability AI", "stability-ai", "https://stability.ai"),
    ("xAI", "xai", "https://x.ai"),
    ("Cohere", "cohere", "https://cohere.com"),
    ("Amazon", "amazon", "https://aws.amazon.com/ai"),
    ("Moonshot AI", "moonshot-ai", "https://www.moonshot.ai"),
    ("Z.ai", "z-ai", "https://z.ai"),
]

CAPABILITIES = [
    ("Chat & Conversation", "chat"),
    ("Reasoning", "reasoning"),
    ("Coding", "coding"),
    ("Automation & Agents", "automation"),
    ("Research", "research"),
    ("Embeddings", "embeddings"),
    ("Image Generation", "image-generation"),
    ("Video Generation", "video-generation"),
    ("Audio & Voice", "audio-voice"),
    ("Vision & Image Understanding", "vision"),
    ("Document Processing", "document-processing"),
    ("Reranking", "reranking"),
    ("Translation", "translation"),
    ("Speech-to-Text", "speech-to-text"),
    ("Text-to-Speech", "text-to-speech"),
]


def model(
    name,
    slug,
    provider,
    model_type,
    pricing_type,
    description,
    website_url,
    documentation_url,
    capabilities,
    **_ignored_metadata,
):
    return {
        "name": name,
        "slug": slug,
        "provider": provider,
        "model_type": model_type,
        "pricing_type": pricing_type,
        "description": description,
        "website_url": website_url,
        "documentation_url": documentation_url,
        "capabilities": tuple(capabilities),
    }


SUPPORTED_MODEL_TYPES = {
    "language",
    "multimodal",
    "coding",
    "embedding",
    "reranking",
    "image",
    "video",
    "audio",
    "research",
    "translation",
}


# Pricing describes the general offering.
# Open weights do not automatically mean open-source.
# Licence uncertainty does not prevent inclusion.

CATALOGUE = [
    # Existing catalogue records: reused or reported, never overwritten.

    model("Gemini 3.1 Flash-Lite", "gemini-3-1-flash-lite", "google", "multimodal", "freemium",
          "Google efficient multimodal model.", "https://ai.google.dev",
          "https://ai.google.dev/gemini-api/docs/models",
          ("chat", "coding", "vision"),
          source_urls=("https://ai.google.dev/gemini-api/docs/models",)),

    model("Gemini 3.8 Flash", "gemini-3-8-flash", "google", "multimodal", "freemium",
          "Google Gemini 3.8 Flash model.", "https://ai.google.dev",
          "https://ai.google.dev/gemini-api/docs/models",
          ("chat", "coding", "reasoning", "vision"),
          source_urls=("https://ai.google.dev/gemini-api/docs/models",)),

    model("Cosmos 3 Nano", "cosmos3-nano", "nvidia", "language", "free",
          "NVIDIA Cosmos 3 Nano open model.", "https://www.nvidia.com",
          "https://www.nvidia.com/en-us/ai/",
          ("chat",)),

    model("Cosmos 3 Nano Reasoner", "cosmos3-nano-reasoner", "nvidia", "research", "free",
          "NVIDIA Cosmos 3 Nano reasoning variant.", "https://www.nvidia.com",
          "https://www.nvidia.com/en-us/ai/",
          ("reasoning",)),

    model("Nemotron 3.5 Bolt E4B", "nemotron-3-5-bolt-e4b", "nvidia", "language", "free",
          "NVIDIA Nemotron 3.5 Bolt model.", "https://www.nvidia.com",
          "https://www.nvidia.com/en-us/ai/",
          ("chat", "coding")),

    model("Nemotron 3.5 Embed 1B", "nemotron-3-5-embed-1b", "nvidia", "embedding", "free",
          "NVIDIA Nemotron embedding model.", "https://huggingface.co/nvidia",
          "https://huggingface.co/nvidia",
          ("embeddings",)),

    model("Nemotron 3.5 Embed 8B", "nemotron-3-5-embed-8b", "nvidia", "embedding", "free",
          "NVIDIA Nemotron embedding model.", "https://huggingface.co/nvidia",
          "https://huggingface.co/nvidia",
          ("embeddings",)),

    model("Nemotron 3.5 Lightning 30B", "nemotron-3-5-lightning-30b-a3b", "nvidia", "language", "free",
          "NVIDIA Nemotron 3.5 Lightning model.", "https://www.nvidia.com",
          "https://www.nvidia.com/en-us/ai/",
          ("chat", "coding")),

    model("Nemotron 3.5 Parse", "nemotron-3-5-parse", "nvidia", "multimodal", "free",
          "NVIDIA document parsing model.", "https://huggingface.co/nvidia",
          "https://huggingface.co/nvidia",
          ("document-processing",)),

    model("Nemotron 3.5 Rerank 8B", "nemotron-3-5-rerank-8b", "nvidia", "reranking", "free",
          "NVIDIA reranking model.", "https://huggingface.co/nvidia",
          "https://huggingface.co/nvidia",
          ("reranking",)),

    model("Nemotron 3.5 Super VL 120B", "nemotron-3-5-super-vl-120b-a12b", "nvidia", "multimodal", "free",
          "NVIDIA Nemotron vision-language model.", "https://huggingface.co/nvidia",
          "https://huggingface.co/nvidia",
          ("vision", "chat")),

    model("Riva Translate 4B Instruct V2", "riva-translate-4b-instruct-v2", "nvidia", "translation", "free",
          "NVIDIA Riva translation model.", "https://huggingface.co/nvidia",
          "https://huggingface.co/nvidia",
          ("translation",)),

    # OpenAI

    model("GPT-5", "gpt-5", "openai", "multimodal", "paid",
          "Unified OpenAI model for coding, writing, health, visual perception and complex work.",
          "https://openai.com", "https://openai.com/index/introducing-gpt-5/",
          ("chat", "reasoning", "coding", "vision", "automation")),

    model("GPT-5 mini", "gpt-5-mini", "openai", "multimodal", "paid",
          "Compact OpenAI GPT-5 variant for faster everyday and coding tasks.",
          "https://openai.com", "https://developers.openai.com/api/docs/models",
          ("chat", "coding", "reasoning", "vision")),

    model("GPT-5 nano", "gpt-5-nano", "openai", "multimodal", "paid",
          "Low-cost OpenAI GPT-5 variant for high-volume tasks.",
          "https://openai.com", "https://developers.openai.com/api/docs/models",
          ("chat", "coding", "reasoning")),

    model("GPT-4.1", "gpt-4-1", "openai", "multimodal", "paid",
          "OpenAI coding-oriented model with strong instruction following and vision.",
          "https://openai.com", "https://developers.openai.com/api/docs/models",
          ("chat", "coding", "vision")),

    model("GPT-4.1 mini", "gpt-4-1-mini", "openai", "multimodal", "paid",
          "Compact OpenAI GPT-4.1 model for lower-latency multimodal work.",
          "https://openai.com", "https://developers.openai.com/api/docs/models",
          ("chat", "coding", "vision")),

    model("GPT-4o", "gpt-4o", "openai", "multimodal", "paid",
          "OpenAI multimodal model for text, vision and audio workflows.",
          "https://openai.com", "https://developers.openai.com/api/docs/models",
          ("chat", "coding", "vision", "audio-voice")),

    model("GPT-4o mini", "gpt-4o-mini", "openai", "multimodal", "paid",
          "Compact OpenAI multimodal model for high-volume applications.",
          "https://openai.com", "https://developers.openai.com/api/docs/models",
          ("chat", "coding", "vision")),

    model("o3", "o3", "openai", "research", "paid",
          "OpenAI reasoning model for complex analysis, mathematics and coding.",
          "https://openai.com", "https://openai.com/index/introducing-o3-and-o4-mini/",
          ("reasoning", "coding", "chat")),

    model("o3-mini", "o3-mini", "openai", "research", "paid",
          "Smaller OpenAI reasoning model with a focus on STEM and coding.",
          "https://openai.com", "https://openai.com/index/openai-o3-mini/",
          ("reasoning", "coding", "chat")),

    model("o4-mini", "o4-mini", "openai", "multimodal", "paid",
          "Efficient OpenAI reasoning model with visual analysis and tool use.",
          "https://openai.com", "https://openai.com/index/introducing-o3-and-o4-mini/",
          ("reasoning", "coding", "vision")),

    model("Sora", "sora", "openai", "video", "paid",
          "OpenAI video generation system for text and image to video.",
          "https://openai.com", "https://openai.com/sora/",
          ("video-generation",)),

    model("GPT-Image-1", "gpt-image-1", "openai", "image", "paid",
          "OpenAI image generation and editing model.",
          "https://openai.com", "https://developers.openai.com/api/docs/models",
          ("image-generation", "vision")),

    # Anthropic

    model("Claude Opus 4", "claude-opus-4", "anthropic", "multimodal", "paid",
          "Anthropic frontier model for sustained coding and agent workflows.",
          "https://www.anthropic.com", "https://www.anthropic.com/news/claude-4",
          ("chat", "reasoning", "coding", "vision", "automation")),

    model("Claude Sonnet 4", "claude-sonnet-4", "anthropic", "multimodal", "paid",
          "Balanced Anthropic model for coding, reasoning and precise instruction following.",
          "https://www.anthropic.com", "https://www.anthropic.com/news/claude-4",
          ("chat", "reasoning", "coding", "vision", "automation")),

    model("Claude Haiku 3.5", "claude-3-5-haiku", "anthropic", "language", "paid",
          "Fast Anthropic model for efficient chat and extraction.",
          "https://www.anthropic.com", "https://docs.anthropic.com/en/docs/about-claude/models",
          ("chat", "coding")),

    model("Claude Opus 4.1", "claude-opus-4-1", "anthropic", "multimodal", "paid",
          "Anthropic advanced coding and long-running agent model.",
          "https://www.anthropic.com", "https://docs.anthropic.com/en/docs/about-claude/models",
          ("chat", "reasoning", "coding", "vision", "automation")),

    # Google

    model("Gemini 2.5 Pro", "gemini-2-5-pro", "google", "multimodal", "freemium",
          "Google advanced reasoning model for code, research and multimodal tasks.",
          "https://ai.google.dev", "https://ai.google.dev/gemini-api/docs/models",
          ("chat", "reasoning", "coding", "vision", "document-processing")),

    model("Gemini 2.5 Flash", "gemini-2-5-flash", "google", "multimodal", "freemium",
          "Google fast multimodal model for general reasoning and agent workflows.",
          "https://ai.google.dev", "https://ai.google.dev/gemini-api/docs/models",
          ("chat", "reasoning", "coding", "vision")),

    model("Gemini 2.5 Flash-Lite", "gemini-2-5-flash-lite", "google", "multimodal", "freemium",
          "Google high-throughput lightweight multimodal model.",
          "https://ai.google.dev", "https://ai.google.dev/gemini-api/docs/models",
          ("chat", "coding", "vision")),

    model("Gemini 2.5 Flash TTS", "gemini-2-5-flash-tts", "google", "audio", "freemium",
          "Google text-to-speech model with expressive audio generation.",
          "https://ai.google.dev", "https://ai.google.dev/gemini-api/docs/models",
          ("text-to-speech", "audio-voice")),

    model("Gemini Embedding", "gemini-embedding", "google", "embedding", "freemium",
          "Google text embedding model for retrieval and semantic search.",
          "https://ai.google.dev", "https://ai.google.dev/gemini-api/docs/embeddings",
          ("embeddings",)),

    model("Imagen 4", "imagen-4", "google", "image", "freemium",
          "Google text-to-image generation model.",
          "https://ai.google.dev", "https://ai.google.dev/gemini-api/docs/models",
          ("image-generation",)),

    model("Veo 3", "veo-3", "google", "video", "freemium",
          "Google video generation model with synchronized audio.",
          "https://ai.google.dev", "https://ai.google.dev/gemini-api/docs/models",
          ("video-generation", "audio-voice")),

    # Meta

    model("Llama 4 Maverick", "llama-4-maverick", "meta", "multimodal", "free",
          "Meta open-weight mixture-of-experts model for text and image use.",
          "https://www.llama.com", "https://www.llama.com/models/",
          ("chat", "reasoning", "coding", "vision")),

    model("Llama 4 Scout", "llama-4-scout", "meta", "multimodal", "free",
          "Meta open-weight multimodal model for long-context workloads.",
          "https://www.llama.com", "https://www.llama.com/models/",
          ("chat", "reasoning", "coding", "vision")),

    model("Llama 3.3 70B", "llama-3-3-70b", "meta", "language", "free",
          "Meta open-weight general-purpose model.",
          "https://www.llama.com", "https://www.llama.com/models/",
          ("chat", "reasoning", "coding")),

    model("Llama 3.2 90B Vision", "llama-3-2-90b-vision", "meta", "multimodal", "free",
          "Meta open-weight vision model for image understanding.",
          "https://www.llama.com", "https://www.llama.com/models/",
          ("chat", "vision", "document-processing")),

    # Microsoft

    model("Phi-4", "phi-4", "microsoft", "language", "free",
          "Microsoft open-weight model for reasoning and instruction tasks.",
          "https://azure.microsoft.com", "https://azure.microsoft.com/en-us/products/ai-model-catalog",
          ("chat", "reasoning")),

    model("Phi-4-mini", "phi-4-mini", "microsoft", "language", "free",
          "Compact Microsoft open-weight model for low-latency workloads.",
          "https://azure.microsoft.com", "https://azure.microsoft.com/en-us/products/ai-model-catalog",
          ("chat", "reasoning")),

    model("Phi-4-multimodal", "phi-4-multimodal", "microsoft", "multimodal", "free",
          "Microsoft open-weight model for speech, vision and text.",
          "https://azure.microsoft.com", "https://azure.microsoft.com/en-us/products/ai-model-catalog",
          ("chat", "vision", "speech-to-text")),

    model("Orca 2", "orca-2", "microsoft", "language", "free",
          "Microsoft open model for reasoning and multi-step tasks.",
          "https://huggingface.co/microsoft", "https://huggingface.co/microsoft",
          ("reasoning", "chat")),

    # Mistral

    model("Mistral Large 2", "mistral-large-2", "mistral", "language", "freemium",
          "Mistral large model for complex reasoning and coding.",
          "https://mistral.ai", "https://docs.mistral.ai/getting-started/models/",
          ("chat", "reasoning", "coding")),

    model("Mistral Small 3.1", "mistral-small-3-1", "mistral", "multimodal", "freemium",
          "Mistral efficient multimodal model.",
          "https://mistral.ai", "https://docs.mistral.ai/getting-started/models/",
          ("chat", "coding", "vision")),

    model("Codestral", "codestral", "mistral", "coding", "paid",
          "Mistral coding model for software completion and editing.",
          "https://mistral.ai", "https://docs.mistral.ai/capabilities/code_generation/",
          ("coding",)),

    model("Pixtral Large", "pixtral-large", "mistral", "multimodal", "freemium",
          "Mistral large vision-language model.",
          "https://mistral.ai", "https://docs.mistral.ai/capabilities/vision/",
          ("chat", "vision", "document-processing")),

    model("Mistral Embed", "mistral-embed", "mistral", "embedding", "paid",
          "Mistral embedding model for semantic retrieval.",
          "https://mistral.ai", "https://docs.mistral.ai/capabilities/embeddings/",
          ("embeddings",)),

    # DeepSeek

    model("DeepSeek-V3", "deepseek-v3", "deepseek", "language", "free",
          "DeepSeek open-weight mixture-of-experts language model for chat and coding.",
          "https://www.deepseek.com", "https://github.com/deepseek-ai/DeepSeek-V3",
          ("chat", "coding", "reasoning")),

    model("DeepSeek-R1", "deepseek-r1", "deepseek", "research", "free",
          "DeepSeek open-weight reasoning model for mathematics and complex analysis.",
          "https://www.deepseek.com", "https://github.com/deepseek-ai/DeepSeek-R1",
          ("reasoning", "coding", "chat")),

    model("DeepSeek-Coder-V2", "deepseek-coder-v2", "deepseek", "coding", "free",
          "Open-weight DeepSeek model specialized for code.",
          "https://github.com/deepseek-ai/DeepSeek-Coder-V2",
          "https://github.com/deepseek-ai/DeepSeek-Coder-V2",
          ("coding",)),

    # Alibaba

    model("Qwen2.5-Max", "qwen2-5-max", "alibaba", "language", "freemium",
          "Alibaba flagship language model for coding, reasoning and chat.",
          "https://qwen.ai", "https://qwen.ai/blog",
          ("chat", "reasoning", "coding")),

    model("Qwen3", "qwen3", "alibaba", "language", "free",
          "Alibaba open-weight model family for reasoning and general language tasks.",
          "https://qwen.ai", "https://qwen.readthedocs.io",
          ("chat", "reasoning", "coding")),

    model("Qwen3-Coder", "qwen3-coder", "alibaba", "coding", "free",
          "Alibaba open-weight model specialized for software engineering.",
          "https://qwen.ai", "https://qwen.readthedocs.io",
          ("coding", "automation")),

    model("Qwen2.5-VL", "qwen2-5-vl", "alibaba", "multimodal", "free",
          "Alibaba open-weight vision-language model for images and documents.",
          "https://qwen.ai", "https://qwen.readthedocs.io",
          ("vision", "document-processing", "chat")),

    model("Qwen2-Audio", "qwen2-audio", "alibaba", "audio", "free",
          "Alibaba open-weight model for audio understanding.",
          "https://qwen.ai", "https://qwen.readthedocs.io",
          ("audio-voice", "speech-to-text")),

    # xAI

    model("Grok 3", "grok-3", "xai", "language", "paid",
          "xAI large language model for reasoning and complex analysis.",
          "https://x.ai", "https://x.ai/news/grok-3",
          ("chat", "reasoning", "coding")),

    model("Grok 3 Mini", "grok-3-mini", "xai", "research", "paid",
          "Compact xAI reasoning model.",
          "https://x.ai", "https://x.ai/news/grok-3",
          ("reasoning", "coding", "chat")),

    # Perplexity

    model("Sonar", "sonar", "perplexity", "research", "paid",
          "Perplexity search-grounded model for answer generation.",
          "https://www.perplexity.ai", "https://docs.perplexity.ai",
          ("research", "chat")),

    model("Sonar Pro", "sonar-pro", "perplexity", "research", "paid",
          "Perplexity higher-capacity search-grounded model.",
          "https://www.perplexity.ai", "https://docs.perplexity.ai",
          ("research", "chat", "reasoning")),

    # Cohere

    model("Command A", "command-a", "cohere", "language", "paid",
          "Cohere enterprise model for chat and agent workflows.",
          "https://cohere.com", "https://docs.cohere.com",
          ("chat", "automation", "coding")),

    model("Command R+", "command-r-plus", "cohere", "research", "paid",
          "Cohere retrieval-augmented generation model.",
          "https://cohere.com", "https://docs.cohere.com",
          ("research", "chat", "automation")),

    model("Embed 4", "embed-4", "cohere", "embedding", "paid",
          "Cohere embedding model for retrieval and search.",
          "https://cohere.com", "https://docs.cohere.com",
          ("embeddings",)),

    model("Rerank 3.5", "rerank-3-5", "cohere", "reranking", "paid",
          "Cohere reranking model for search relevance.",
          "https://cohere.com", "https://docs.cohere.com",
          ("reranking", "research")),

    # Amazon

    model("Amazon Nova Pro", "amazon-nova-pro", "amazon", "multimodal", "paid",
          "Amazon Nova multimodal model for text and vision.",
          "https://aws.amazon.com/nova", "https://docs.aws.amazon.com/nova",
          ("chat", "vision", "reasoning", "coding")),

    model("Amazon Nova Lite", "amazon-nova-lite", "amazon", "multimodal", "paid",
          "Amazon efficient multimodal model.",
          "https://aws.amazon.com/nova", "https://docs.aws.amazon.com/nova",
          ("chat", "vision")),

    model("Amazon Nova Canvas", "amazon-nova-canvas", "amazon", "image", "paid",
          "Amazon text-to-image generation model.",
          "https://aws.amazon.com/nova", "https://docs.aws.amazon.com/nova",
          ("image-generation",)),

    model("Amazon Nova Reel", "amazon-nova-reel", "amazon", "video", "paid",
          "Amazon text and image to video generation model.",
          "https://aws.amazon.com/nova", "https://docs.aws.amazon.com/nova",
          ("video-generation",)),

    # ElevenLabs

    model("Eleven v3", "eleven-v3", "elevenlabs", "audio", "paid",
          "ElevenLabs expressive speech synthesis model.",
          "https://elevenlabs.io", "https://elevenlabs.io/docs",
          ("text-to-speech", "audio-voice")),

    model("Eleven Multilingual v2", "eleven-multilingual-v2", "elevenlabs", "audio", "paid",
          "ElevenLabs multilingual speech synthesis model.",
          "https://elevenlabs.io", "https://elevenlabs.io/docs",
          ("text-to-speech", "audio-voice", "translation")),

    model("Scribe v2", "scribe-v2", "elevenlabs", "audio", "paid",
          "ElevenLabs speech-to-text model.",
          "https://elevenlabs.io", "https://elevenlabs.io/docs",
          ("speech-to-text", "audio-voice")),

    # Stability, Midjourney, Runway

    model("Stable Diffusion 3.5 Large", "stable-diffusion-3-5-large", "stability-ai", "image", "free",
          "Open-weight Stability AI text-to-image model.",
          "https://stability.ai", "https://stability.ai/news/stable-diffusion-3-5",
          ("image-generation",)),

    model("Stable Audio 2", "stable-audio-2", "stability-ai", "audio", "paid",
          "Stability AI text-to-audio generation model.",
          "https://stability.ai", "https://stability.ai/news",
          ("audio-voice",)),

    model("Midjourney V7", "midjourney-v7", "midjourney", "image", "paid",
          "Midjourney hosted image generation model.",
          "https://www.midjourney.com", "https://docs.midjourney.com",
          ("image-generation",)),

    model("Runway Gen-4", "runway-gen-4", "runway", "video", "paid",
          "Runway text and image to video generation model.",
          "https://runwayml.com", "https://help.runwayml.com",
          ("video-generation",)),

    model("Runway Act-One", "runway-act-one", "runway", "video", "paid",
          "Runway performance-driven character animation model.",
          "https://runwayml.com", "https://help.runwayml.com",
          ("video-generation",)),

    # Moonshot and Z.ai

    model("Kimi K2", "kimi-k2", "moonshot-ai", "language", "free",
          "Moonshot open-weight model for agentic and coding workloads.",
          "https://www.moonshot.ai", "https://github.com/MoonshotAI/Kimi-K2",
          ("chat", "coding", "automation")),

    model("GLM-4.5", "glm-4-5", "z-ai", "multimodal", "free",
          "Z.ai open-weight model for reasoning and coding.",
          "https://z.ai", "https://huggingface.co/zai-org",
          ("chat", "coding", "reasoning")),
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
        description="Seed the TokenTrail AI model directory."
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
        new_providers = []
        new_capabilities = []
        new_models = []
        existing_models = []
        missing_data = []

        # Reuse existing providers by slug or normalized name.
        all_providers = session.execute(
            select(ModelProvider)
        ).scalars().all()

        providers_by_name = {}
        for provider in all_providers:
            providers_by_name.setdefault(
                normalize_name(provider.name), provider
            )

        for name, slug, website_url in PROVIDERS:
            existing = get_one(session, ModelProvider, slug)

            if existing is None:
                existing = providers_by_name.get(normalize_name(name))

            if existing:
                provider_objects[slug] = existing
            else:
                new_providers.append((name, slug, website_url))

        # Reuse existing capabilities or prepare new ones.
        for name, slug in CAPABILITIES:
            existing = get_one(session, ModelCapability, slug)

            if existing:
                capability_objects[slug] = existing
            else:
                new_capabilities.append((name, slug))

        # Identify new and existing models.
        for item in CATALOGUE:
            existing = get_one(session, AIModel, item["slug"])

            if existing:
                existing_models.append(
                    f"{item['name']} ({item['slug']})"
                )
                continue

            if (
                item["provider"] not in provider_objects
                and not any(
                    slug == item["provider"]
                    for _, slug, _ in new_providers
                )
            ):
                missing_data.append(
                    f"{item['name']}: provider {item['provider']} not found"
                )

            for capability_slug in item["capabilities"]:
                if (
                    capability_slug not in capability_objects
                    and not any(
                        slug == capability_slug
                        for _, slug in new_capabilities
                    )
                ):
                    missing_data.append(
                        f"{item['name']}: capability {capability_slug} not found"
                    )

            if item["model_type"] not in SUPPORTED_MODEL_TYPES:
                missing_data.append(
                    f"{item['name']}: unsupported model type {item['model_type']}"
                )

            if item["pricing_type"] not in ("free", "freemium", "paid"):
                missing_data.append(
                    f"{item['name']}: invalid pricing type {item['pricing_type']}"
                )

            new_models.append(item)

        print("\nTokenTrail AI Model Directory")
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
            "New models",
            [f"{item['name']} ({item['slug']})" for item in new_models],
        )
        print_list("Existing models skipped", existing_models)
        print_list("Missing or invalid references", missing_data)

        print("\nSummary")
        print(f"  Providers to add: {len(new_providers)}")
        print(f"  Capabilities to add: {len(new_capabilities)}")
        print(f"  Models to add: {len(new_models)}")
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
            + len(new_models)
        )

        print(f"\nThis will insert {total} new records.")

        if input("Type APPLY to confirm: ").strip() != "APPLY":
            print("Cancelled. No database changes were made.")
            session.rollback()
            return

        try:
            # Create providers.
            for name, slug, website_url in new_providers:
                record = ModelProvider(
                    name=name,
                    slug=slug,
                    website_url=website_url,
                )
                session.add(record)
                provider_objects[slug] = record

            session.flush()

            # Create capabilities.
            for name, slug in new_capabilities:
                record = ModelCapability(
                    name=name,
                    slug=slug,
                )
                session.add(record)
                capability_objects[slug] = record

            session.flush()

            # Create models and capability relationships.
            for item in new_models:
                provider = provider_objects.get(item["provider"])

                if provider is None:
                    provider = get_one(
                        session, ModelProvider, item["provider"]
                    )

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

            session.commit()

            print("\nSeed completed successfully.")
            print(f"  Providers added: {len(new_providers)}")
            print(f"  Capabilities added: {len(new_capabilities)}")
            print(f"  Models added: {len(new_models)}")

        except Exception as error:
            session.rollback()
            print("\nDatabase operation failed. All changes were rolled back.")
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
