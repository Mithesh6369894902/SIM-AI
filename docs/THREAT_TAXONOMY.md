# SIM AI — Threat Taxonomy

| Engine | Supported Categories | Context Modifiers |
|---|---|---|
| **SIM MindGuard** | `emotional_coercion`, `guilt_pressure`, `secrecy_demand`, `isolation_attempt`, `controlling_monitoring` | Single quoted/historical phrases downgraded to `low`; repeated or post-refusal escalated |
| **SIM ThreatGuard** | `immediate_physical_danger`, `exposure_or_sextortion_threat`, `coercive_demand`, `repeated_harassment` | Distinguishes `direct` vs `quoted`/`historical`; never suppresses urgent physical danger guidance |
| **SIM PrivacyGuard** | `credential_exposure`, `cumulative_privacy_exposure`, `single_category_<cat>` | Aggregates across chronological message positions without retaining raw PII |
| **SIM FraudGuard** | `advance_fee_or_registration_payment`, `credential_or_otp_harvesting`, `unrealistic_financial_promise`, `artificial_urgency_or_impersonation` | Distinguishes suspicion from verified fraud; never fetches user-supplied URLs |
