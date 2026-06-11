from datetime import datetime


class MemoryService:
    """In-memory conversation context storage."""

    # In-memory storage
    _context = {
        "last_vehicle_id": None,
        "last_model_name": None,
        "last_plant": None,
        "last_intent": None,
        "last_query": None,
        "updated_at": None,
    }

    @classmethod
    async def get_context(cls) -> dict:
        """Get stored conversation context."""
        return {
            "last_vehicle_id": cls._context.get("last_vehicle_id"),
            "last_model_name": cls._context.get("last_model_name"),
            "last_plant": cls._context.get("last_plant"),
            "last_intent": cls._context.get("last_intent"),
            "last_query": cls._context.get("last_query"),
        }

    @classmethod
    async def save_context(
        cls,
        *,
        vehicle_id=None,
        model_name=None,
        plant=None,
        intent=None,
        query=None,
    ):
        """Save conversation context to in-memory storage."""
        if vehicle_id:
            cls._context["last_vehicle_id"] = vehicle_id
        if model_name:
            cls._context["last_model_name"] = model_name
        if plant:
            cls._context["last_plant"] = plant
        if intent:
            cls._context["last_intent"] = intent
        if query:
            cls._context["last_query"] = query
        cls._context["updated_at"] = datetime.utcnow()

    @classmethod
    async def save_vehicle_context(cls, vehicle_id: str):
        await cls.save_context(vehicle_id=vehicle_id)

    @classmethod
    async def get_last_vehicle(cls):
        ctx = await cls.get_context()
        return ctx.get("last_vehicle_id")

    @classmethod
    def format_context_for_planner(cls, context: dict) -> str:
        if not context:
            return "No prior conversation context."

        lines = ["Conversation context from previous messages:"]
        if context.get("last_vehicle_id"):
            lines.append(f"- Last vehicle discussed: {context['last_vehicle_id']}")
        if context.get("last_model_name"):
            lines.append(f"- Last model discussed: {context['last_model_name']}")
        if context.get("last_plant"):
            lines.append(f"- Last plant discussed: {context['last_plant']}")
        if context.get("last_intent"):
            lines.append(f"- Previous intent: {context['last_intent']}")
        if context.get("last_query"):
            lines.append(f"- Previous query: {context['last_query']}")

        lines.append(
            "If the current query is a follow-up (e.g. 'maintenance?', "
            "'which is more efficient?', 'and sales?'), reuse relevant context."
        )
        return "\n".join(lines)

    @classmethod
    async def enrich_query(cls, user_query: str) -> str:
        """Expand terse follow-up queries using stored context."""
        ctx = await cls.get_context()
        q = user_query.strip().lower()

        follow_ups = {
            "maintenance", "maintenance?", "health", "health?",
            "diagnostics", "diagnostics?", "service", "service?",
            "and sales", "sales?", "production?", "efficiency?",
        }

        if q in follow_ups or len(q.split()) <= 2:
            parts = [user_query]
            if ctx.get("last_vehicle_id") and any(
                w in q for w in ("maintenance", "health", "diagnostic", "service")
            ):
                parts.append(f"(for vehicle {ctx['last_vehicle_id']})")
            if ctx.get("last_plant") and any(
                w in q for w in ("efficiency", "production", "plant", "sales")
            ):
                parts.append(f"(for {ctx['last_plant']})")
            if ctx.get("last_model_name") and "sales" in q:
                parts.append(f"(for {ctx['last_model_name']})")
            return " ".join(parts)

        return user_query
