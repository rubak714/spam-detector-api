from spam_detector.check import describe


def test_shows_the_verdict_and_every_word(model):
    answer = describe(model, "Claim your free cash prize, call 09061701461 or visit www.win.com")
    assert answer.startswith("SPAM")
    assert "09061701461" in answer


def test_normal_message(model):
    assert describe(model, "Hey Sam, see you at the cafe").startswith("not spam")


def test_warns_about_a_strange_address(model):
    assert "Look twice: bit.ly" in describe(model, "Your parcel: https://bit.ly/x1")
