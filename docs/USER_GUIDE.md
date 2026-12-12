# User guide

Start the CLI or Streamlit interface from the [README](../README.md). Provide synthetic onboarding details conversationally or as labeled fields.

Try these prompts in order.

1. Find a 40-year pure term policy with minimum 1 crore coverage.
2. Compare the first two policies.
3. What is the grace period of the second policy?
4. What are its exclusions?
5. Increase minimum coverage to INR 2 crore.

An exact 20-year pure-term request returns no match. To allow a term preference to move by the configured tolerance, say “around” before the duration. The response identifies when this flexibility was used.

Commands include `help`, `profile`, `status`, `resume`, `new chat`, `reset`, `clear memory`, `exit` and `quit`. After restarting, complete onboarding again, run `resume`, then `confirm resume`. After `clear memory`, type `confirm clear memory` to delete saved summaries. Close a session with `exit` to attempt saving pending changes. Unexpected termination recovers the most recent committed checkpoint.

## Numeric requests and recovery

Specify years for a policy duration, days for a waiting or grace period, and INR, lakh, crore or rupees for an amount. Use exact, minimum, maximum or approximately to clarify the intended comparison. The assistant requests clarification for unsupported negation or incompatible bounds. Closing a browser tab can leave the profile owned by the running app until the inactivity lease allows a new session. Explicit `exit` attempts a final checkpoint.

Look up a policy by typing its UIN, such as `SSI674N35V01`. For a specific detail, ask “What is the grace period for SSI674N35V01?” Comparisons can mix UINs and document IDs.

Use “at least 30 days grace period” or “a waiting period of at most 30 days” to set inclusive day bounds. Grace, waiting, and free-look constraints each accept an exact, minimum, or maximum number of days.
