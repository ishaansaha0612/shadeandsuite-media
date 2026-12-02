# shadeandsuite-media

Reels engine and public video hosting for Instagram @shadeandsuite.

- `engine/render.py specs/<id>.json out/` renders a 1080x1920 reel with original code-generated music.
- `engine/verify.py specs/<id>.json out/` is the automated quality gate.
- `STRATEGY.md` is the playbook. `VERIFIER.md` is the brief for the independent check.
- Finished videos live in `reels/<date>/` and are served by GitHub Pages so Buffer can fetch them.

Hook, caption and humanizer tools in `tools/` come from Jakeschincariol/instagram-agent-skill (MIT, see LICENSE file).
Fonts: Bricolage Grotesque and Figtree (SIL Open Font License).
