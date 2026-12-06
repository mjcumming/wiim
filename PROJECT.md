# WiiM integration

WiiM is the Home Assistant integration for WiiM and LinkPlay speakers. It creates the entities, services, and config flow. Device communication, parsing, capabilities, and player and group behavior live in [pywiim](https://github.com/mjcumming/pywiim).

## Where to read

| Question | Document |
| --- | --- |
| How the integration is put together | [ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| How to test | [TESTING-CONSOLIDATED.md](docs/TESTING-CONSOLIDATED.md) |
| Rules, releases, and which repo owns a change | [DEVELOPMENT-RULES.md](docs/DEVELOPMENT-RULES.md) |
| Decisions | [docs/adr/](docs/adr/README.md) |
| How to contribute | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Agent instructions | [AGENTS.md](AGENTS.md) |

`ARCHITECTURE.md` is the spec. `TESTING-CONSOLIDATED.md` is the testing doc. ADRs stay in `docs/adr/` with four-digit names. Don't renumber a published ADR.

## Writing docs

Docs are for people, not for the next agent.

- Start from the reader's questions: what it does, what you would use it for, why it exists, how it works, how you set it up, and what it doesn't do. Take the answers from the code. Other docs may be stale.
- One page, one job: a tutorial, a how-to, reference, or an explanation. The README is the front door: what it is, why you'd want it, how to install it, and where to go next.
- Write in a plain, professional voice. Never use the first person, and never name the maintainer. The product is the subject ("WiiM reports..."), and guides talk to the reader as "you". Contractions are fine where they read naturally. No hype, no slogans, no jokes.
- Say each thing once. Put a caveat in one limitations section.
- Keep these out of user docs: inline ADR or rule numbers, version history, test counts and coverage, and hard-wrapped prose.
- Cut the AI tells: "X, not Y" contrasts, a bold label on every bullet, lists padded out for rhythm, noun piles, passive voice that hides who does what, and stock words such as robust, seamless, comprehensive, leverage, and ensure.
- When behavior changes, edit the section that owns it.
- Don't invent facts. If something needs the maintainer's knowledge, ask before writing it.
