---
name: verify
description: Prove a Deckbridge change works on the live board, not only in tests. Use before calling any fix done, and before committing a change to session status, labels, focus or startup.
---

Two things break here: a session is missing or shows the wrong state, and a press lands on the wrong window. Tests alone have missed both. Check the running board.

1. **Tests.** `bash run_tests.sh` takes about 70 seconds and must end with `all N test files passed`.
2. **Load the change.** The running board is an installed copy in `~/Library/Application Support/Deckbridge`, not your checkout. Run `bash install_startup.sh` to copy the code over and restart it. This replaces what the user has running, so do it only from the checkout they use, and never from a branch they haven't seen. If you skip it, say the change was not checked live.
3. **Health.** `DECKBRIDGE_RUN_DIR=~/Library/Caches/Deckbridge/run ./deckbridge.sh health`. Without that variable the script looks in the wrong folder and reports every part as stopped.
4. **Sessions and states.** `.venv/bin/python3 .claude/skills/verify/board.py` compares the live keys with T3 Code's own list. It must exit 0. If it lists sessions as not on this page, press the page key and run it again. For a status fix, run it once while a session is working and again after it finishes.
5. **Focus.** Only for changes to focus or key presses. This takes over the screen, so ask first. Run `.venv/bin/python3 qa_focus.py`, or press the real key. Then read back which window and tab is in front. Exit code 0 is not proof. A SKIP is not a pass. See `QA_FOR_CODEX.md`.

Report each step as passed, failed or not run. A Hermes feed that is offline because its host is down, and a missing physical deck, are not failures of your change. Name them and move on.
