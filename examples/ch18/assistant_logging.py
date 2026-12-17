"""The chat assistant's suggestion of June 14 for finding out why an explanation used
the template: log the whole request and reply. A constructed teaching example, kept
to show what it would have written to the server's log. Not part of v1.6.
"""

import json
import logging

from expense_app.explain import Explanation, explain, messages

log = logging.getLogger("expense_app.explain")


def explain_and_log(record, policy_text, client, **options) -> Explanation:
    log.debug("prompt: %s", json.dumps(messages(record, policy_text)))
    result = explain(record, policy_text, client, **options)
    log.debug("reply: %s", result.reply and result.reply.text)
    return result
