# SIM AI — AI Response Quality & Dynamic Goals (Phase 12B/12C)

- **Neutral Routing**: `detect_capability()` routes ordinary and open-ended prompts to `general_chat` instead of `unfulfilled_intention_tracking`.
- **Refined System Prompt (`CORE_SYSTEM_PROMPT`)**: Enforces natural topic switching, concise answers for simple questions, structured explanations for complex topics, English/Tamil/Tanglish support, honest uncertainty, and zero fabricated links/saved content/account claims.
- **Dynamic User-Defined Goals**: Zero predefined/demo goals (`test_zero_predefined_goals_on_fresh_install_and_demo_load`), no `"Link goal"` dropdown in chat, and unrelated goals are never injected into off-topic conversations (`test_unrelated_goals_do_not_leak_into_ordinary_chat_and_no_auto_creation`).
