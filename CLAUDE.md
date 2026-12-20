# blog-automation

Pushes Markdown posts from `posts/` into the Momos blog's Framer CMS collection as drafts. See README.md.

- Only ever create or update **drafts** (`draft: true`). Never call `framer.publish()` or `framer.deploy()`, and never modify an item that is already live. A person reviews and publishes in Framer.
  - Two exceptions, approved by the blog owner. Never extend either to other edits:
    - `scripts/insert-takeaways.mjs` may edit live Blog posts, only to append a "Key takeaways" heading and list to the end of Section 1. It backs up each post first (`backups/`) and can `--restore`. Don't move sections: the template pins embeds to each section slot.
    - `scripts/fix-translated-slugs.mjs` (one-off) gives 11 posts that shared a translated slug their own slug, as listed in it. It backs up the old slugs and can `--restore`.
- Field names live in `blog.config.json`. If a field is missing, run `npm run inspect` (read-only) instead of guessing.
- Run `npm run draft -- <post> --dry-run` before a real run.
- Needs `FRAMER_PROJECT_URL`, `FRAMER_API_KEY`, and network access to `api.framer.com`. Never ask for the API key in chat.

## How to code (Karpathy rules)

These four rules come from Andrej Karpathy's notes on where AI coding agents go wrong. They apply to every code change in this repo. When another rule in this file is more specific, follow that one.

### 1. Think before coding
- Read the code you're about to change, and the code that calls it, before you edit anything.
- If a request could mean more than one thing, say what you're assuming. If a wrong guess would be costly, ask first.
- If you see a simpler way to reach the goal, say so before you build the harder one.

### 2. Simplicity first
- Write the least code that solves the problem. Skip options, layers and "just in case" code that nobody asked for.
- If 200 lines could be 50, rewrite it, so the next person has less to read.

### 3. Surgical changes
- Touch only what the task needs. Don't reformat or rename nearby code, so the diff stays easy to review.
- Match the style the file already uses.
- Remove only the dead code your own change created. Mention other dead code in your summary instead of deleting it.

### 4. Goal-driven execution
- Turn each task into a check you can run. For a bug, write a test that fails first, then make it pass.
- For work with several steps, write a short plan with a check for each step.
- Before you say you're done, run the checks and report what passed and what didn't.
