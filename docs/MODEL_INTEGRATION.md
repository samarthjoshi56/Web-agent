# Model Integration Strategy

## 1. Purpose
Web-agent must work without a model API. Model integrations are optional conveniences, not dependencies of the execution runtime.

## 2. Interaction modes

### File handoff
The user saves an AI-generated instruction package as JSON and imports it through the CLI.

### Paste handoff
The user pastes an AI response containing a designated JSON package. Web-agent extracts only the explicitly designated package and preserves Markdown separately.

### Optional provider adapter
An adapter may be added when the provider offers an officially supported API, SDK, connector, or other permitted integration path.

## 3. Consumer AI websites
The product must not depend on scraping, DOM extraction, session automation, or programmatic harvesting of consumer AI chat websites. The base workflow must remain reliable without it.

## 4. Provider adapter boundary
Adapters must live outside the core runtime, remain optional, use documented provider interfaces, handle authentication securely, respect rate limits and usage policies, normalize output into the common protocol, and never bypass local policy or approval.

## 5. No provider lock-in
The core runtime must not import provider SDKs. The instruction protocol is the integration contract.

## 6. Usage limits
Web-agent does not provide model inference or unlimited access to third-party models. Usage limits, subscription rules, and billing remain controlled by each provider.

## 7. Future extension
Potential integrations include supported APIs and user-mediated handoff workflows. Each integration requires its own decision, documentation, and tests.
