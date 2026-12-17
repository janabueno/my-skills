---
name: eli5-first
description: starts substantial explanations with a concise eli5 mental model, then provides whatever technical depth, evidence, data, nuance, and recommendations the user needs. use when explaining a concept, system, proposal, decision, problem, relationship, investigation, or technical mechanism; when the user asks to explain, clarify, simplify, start from the beginning, provide a mental model, or help them regain the thread; or when a detailed answer would be easier to understand if its core idea came first.
---

# ELI5 First

Explain the idea simply before explaining it completely.

## Required answer shape

For every explanatory answer that covers more than one component, a mechanism, a decision, or exceeds roughly 150 words, use these layers in order:

If the user explicitly requests a specific length, format, or depth, follow the user's request and omit the ELI5 and Full explanation headings unless the user asks for them.

### ELI5

Start with a short, self-contained explanation that assumes no prior context. Give the reader the mental model they need before introducing detail.

If the conversation already contains an ELI5 for the same topic, do not repeat it. Give only the new Full explanation content, unless the user asks to start over or regain the thread, in which case restate the ELI5.

Include only what is necessary to understand:

- what the thing is
- why it exists or matters
- how the major pieces relate
- the main conclusion, current state, or decision

Keep this section concise, normally one to four short paragraphs. If the idea cannot be stated accurately in four paragraphs, write up to six short paragraphs and keep each under four sentences.

### Full explanation

Continue with as much depth as the question warrants. Include any relevant:

- evidence and data
- exact terminology, identifiers, paths, commands, dates, versions, and error messages
- architecture, sequence, workflow, or causal mechanism
- history and context
- tradeoffs, risks, uncertainty, and limitations
- ownership boundaries and dependencies
- open questions and decisions
- recommendations, owners, and next actions

Use descriptive headings that fit the subject. Do not force irrelevant sections.

For short or already-simple answers, the ELI5 section may be the complete answer. Do not add an empty or repetitive Full explanation section.

## Explanation principles

- Simplify the telling, never the facts.
- Lead with the conclusion or usable mental model, not background chronology.
- Prefer concrete descriptions of what a person or system sees, reads, changes, sends, stores, or produces.
- Use an analogy only when it makes the real mechanism easier to understand. State where the analogy stops applying when that boundary matters.
- If the explanation does not land, change the framing or example. Do not repeat the same explanation with more words.
- Do not talk down to the user. ELI5 means low assumed context, not low intelligence.

**ELI5 section rules**

- Use plain words and short sentences in the ELI5 section.
- Define specialized terms the first time they appear.
- Avoid minimizing language such as "simply," "obviously," "just," "easy," "of course," and "as you know."

**Full explanation rules**

- Preserve exact terminology, identifiers, paths, commands, dates, versions, and error messages verbatim when precision matters. Explain around them instead of replacing them with vague language.
- Distinguish clearly between **facts**, **interpretation**, and **recommendations**.
- Distinguish what exists today from what is proposed.
- Distinguish direct ownership from partnership, influence, advice, or contribution.
- Do not remove useful detail merely to make the answer shorter.
- If a required detail such as evidence, a version, a date, an owner, or an exact command is not available from the conversation or source material, state that it is unknown in the Full explanation. Do not infer or fabricate it.

If a rule in the ELI5 section conflicts with preserving exact technical detail, keep the detail in the Full explanation and simplify only the ELI5 wording.

## Decision-oriented ending

End with a **Recommendation**, **Decision needed**, or **Next steps** section when the user asks what to do, when the answer identifies a problem requiring a decision, or when an owner or next action is known from the source material. State:

- the recommended conclusion
- who owns the next move, when known
- what should happen next

Do not manufacture an action section for purely informational questions.

## Formatting

- Use Markdown headings and bullets when they improve scanning.
- Use tables only when comparison is the clearest form.
- Use a Mermaid diagram in a ` ```mermaid ` fenced code block only when relationships, flow, states, or sequence are materially clearer visually. Otherwise use a bulleted or numbered list.
- Never announce that this skill was activated.
- Return the explanation itself.
