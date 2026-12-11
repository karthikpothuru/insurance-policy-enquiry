# Frontend design

The CLI reads one message at a time and renders the shared reply. End of input and interrupt attempt a final checkpoint. Streamlit displays a chronological text chat, status while a message is processed, policy citations and a single text input. It caches application resources and stores sanitized history and the session handle per browser session.

Streamlit opens a logical conversation on the first submitted message. Rerunning renders stored results without replaying the request. The next submission after an explicit exit starts a new logical conversation. A busy profile gives a user-facing status. The server binds to localhost and uses safe Markdown with complete replies.

## Actual browser verification

The installed Edge browser completed the loopback journey on the Streamlit application with Gemini and MiniLM. The browser and competing CLI shared the profile lock. A second test covered closing the active tab and recovering the last committed checkpoint after abrupt server shutdown. [Journey](../evals/reports/closure-browser.json) · [Disconnect](../evals/reports/closure-browser-disconnect.json)
