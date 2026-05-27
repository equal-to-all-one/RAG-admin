from dataclasses import asdict, dataclass
from typing import List

from django.conf import settings
from django.db import transaction

from application.knowledge_base.chat_providers import ChatProviderError, get_chat_provider
from application.knowledge_base.models import Conversation, KnowledgeBase, Message
from application.knowledge_base.retrieval import RetrievalResult, search_knowledge_base_chunks


class ChatAskError(Exception):
    def __init__(self, message: str, conversation_id: int | None = None, assistant_message_id: int | None = None):
        super().__init__(message)
        self.conversation_id = conversation_id
        self.assistant_message_id = assistant_message_id


@dataclass
class ChatAskResult:
    conversation_id: int
    user_message_id: int
    assistant_message_id: int
    answer: str
    provider: str
    model: str
    citations: List[dict]


def _conversation_title(question: str) -> str:
    return question[:80] or "Untitled conversation"


def _citation_payload(results: List[RetrievalResult]) -> List[dict]:
    return [asdict(result) for result in results]


def _build_messages(question: str, citations: List[dict]) -> List[dict]:
    context_blocks = []
    for index, citation in enumerate(citations, start=1):
        content = (citation["content"] or "")[:1500]
        context_blocks.append(
            f"[{index}] file={citation['document_file_name']} chunk={citation['chunk_id']} score={citation['score']}\n{content}"
        )
    context = "\n\n".join(context_blocks)
    return [
        {
            "role": "system",
            "content": (
                "You are a knowledge-base QA assistant. Answer only from the provided sources. "
                "If the sources do not contain enough information, say that the document context is insufficient. "
                "Keep the answer concise and mention source numbers when useful."
            ),
        },
        {
            "role": "user",
            "content": f"Question:\n{question}\n\nSources:\n{context}",
        },
    ]


def ask_knowledge_base(user, knowledge_base_id: int, question: str, top_k: int, conversation_id: int | None = None) -> ChatAskResult:
    knowledge_base = KnowledgeBase.objects.get(id=knowledge_base_id)
    provider_name = settings.CHAT_PROVIDER
    model_name = settings.CHAT_MODEL

    with transaction.atomic():
        if conversation_id:
            conversation = Conversation.objects.select_for_update().get(id=conversation_id, knowledge_base=knowledge_base)
        else:
            conversation = Conversation.objects.create(
                knowledge_base=knowledge_base,
                title=_conversation_title(question),
                provider=provider_name,
                model=model_name,
                creator=user,
            )

        user_message = Message.objects.create(
            conversation=conversation,
            role="user",
            content=question,
            provider=provider_name,
            model=model_name,
            creator=user,
        )

    retrieval_results = search_knowledge_base_chunks(knowledge_base_id=knowledge_base_id, query=question, top_k=top_k)
    citations = _citation_payload(retrieval_results)

    if not citations:
        answer = "I do not have enough document context to answer this question."
        assistant_message = Message.objects.create(
            conversation=conversation,
            role="assistant",
            content=answer,
            citations=[],
            provider=provider_name,
            model=model_name,
            creator=user,
        )
        return ChatAskResult(conversation.id, user_message.id, assistant_message.id, answer, provider_name, model_name, [])

    provider = get_chat_provider()
    try:
        completion = provider.complete(_build_messages(question, citations))
    except ChatProviderError as exc:
        assistant_message = Message.objects.create(
            conversation=conversation,
            role="assistant",
            content="",
            citations=citations,
            provider=provider_name,
            model=model_name,
            status="failed",
            error_message=str(exc),
            creator=user,
        )
        raise ChatAskError(str(exc), conversation.id, assistant_message.id) from exc

    assistant_message = Message.objects.create(
        conversation=conversation,
        role="assistant",
        content=completion.answer,
        citations=citations,
        provider=provider_name,
        model=model_name,
        status="completed",
        prompt_tokens=completion.prompt_tokens,
        completion_tokens=completion.completion_tokens,
        total_tokens=completion.total_tokens,
        creator=user,
    )
    conversation.provider = provider_name
    conversation.model = model_name
    conversation.save(update_fields=["provider", "model", "update_datetime"])

    return ChatAskResult(
        conversation_id=conversation.id,
        user_message_id=user_message.id,
        assistant_message_id=assistant_message.id,
        answer=completion.answer,
        provider=provider_name,
        model=model_name,
        citations=citations,
    )
