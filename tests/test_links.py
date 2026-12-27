import pytest

from spam_detector.links import HIDDEN, IMITATION, link_warnings


def reasons(text):
    return [w["reason"] for w in link_warnings(text)]


@pytest.mark.parametrize(
    "text",
    [
        "Royal Mail: pay the £1.10 fee: royalmail-redelivery.co",
        "Revolut: was this you? Cancel at http://rev0lut.pw",
        "Apple: your account is locked: apple.verify-online.site/claim",
        "Apple: your account is locked: www.apple.verify-online.site",
        "Barсlays: confirm at barclays24.link",  # the c in the name is Cyrillic
    ],
)
def test_an_imitated_address_gets_a_warning(text):
    assert reasons(text) == [IMITATION]


def test_a_short_link_hides_where_it_leads():
    assert link_warnings("Track your parcel: https://bit.ly/x1 or bit.ly/x2") == [
        {"address": "bit.ly", "reason": HIDDEN}
    ]


@pytest.mark.parametrize(
    "text",
    [
        "Royal Mail: track it at https://www.royalmail.com/track",
        "Barclays: read it at www.pay.barclays.co.uk",
        "Lloyds: your card is due. Pay at lloydsbank.com",
        "Crédit Agricole: see www.credit-agricole.fr",
        "Detran: your application is ready at detran.sp.gov.br",
        "Here is the recipe https://www.bbcgoodfood.com/recipes/soup",
        "ok.see you there.goodnight",
        "",
    ],
)
def test_ordinary_addresses_get_no_warning(text):
    assert link_warnings(text) == []
