from expense_model import ApprovalRequest
from notifier_strategy import EmailNotifier, TextMessageNotifier, tell_approver

REQUEST = ApprovalRequest("R-9", "X-9", "E-103", "test")


def test_each_strategy_reaches_the_approver_about_the_same_line():
    for notifier in (EmailNotifier(), TextMessageNotifier()):
        sent = tell_approver(REQUEST, notifier)
        assert "E-103" in sent and "X-9" in sent


def test_a_new_strategy_needs_no_change_to_tell_approver():
    class RecordingNotifier:  # no shared parent class: the Protocol only needs send()
        def __init__(self):
            self.sent = []

        def send(self, request):
            self.sent.append(request.request_id)
            return "recorded"

    recorder = RecordingNotifier()
    assert tell_approver(REQUEST, recorder) == "recorded"
    assert recorder.sent == ["R-9"]
