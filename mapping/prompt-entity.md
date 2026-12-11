# Prompt template (identical for every LLM)

You are helping map public-sector open-source publication. Entity: {{NAME}} ({{LEVEL}}, {{COUNTRY}}).
1. Does this body publish software under an open-source licence for reuse (GitHub/GitLab/Codeberg/own forge/national catalogue)? Give the official URLs.
2. Which publicly owned in-house IT company/association (local term: {{LOCAL_TERM}}) serves it? Name, legal form, owners, website.
3. Does that company publish open source? URLs.
Rules: give only URLs you are confident exist; say "unknown" rather than guess; no e-mail addresses or personal data; answer as JSON: {"oss_urls":[],"inhouse":[{"name":"","legal_form":"","url":"","oss_urls":[]}],"unknown":[]}.
