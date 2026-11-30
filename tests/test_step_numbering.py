"""Hierarchical step numbering (1.1, 2.1 …) for sectioned documents."""

from ml_model.gmp.database import assign_step_numbers

from util import burn_superadmin, make_owner, auth


def _nums(sections):
    return [s["display_number"] for s in assign_step_numbers([{"section": x} for x in sections])]


def test_flat_when_no_sections():
    assert _nums(["", "", ""]) == ["1", "2", "3"]


def test_hierarchical_within_sections():
    assert _nums(["Prep", "Prep", "Run", "Run"]) == ["1.1", "1.2", "2.1", "2.2"]


def test_mixed_sectioned_and_loose_steps():
    assert _nums(["", "Setup", "Setup", ""]) == ["1", "2.1", "2.2", "3"]


def test_non_contiguous_repeat_is_a_new_section():
    # a section that reappears after another is a distinct group (matches dividers)
    assert _nums(["A", "B", "A"]) == ["1.1", "2.1", "3.1"]


def test_display_number_served_from_api(client):
    burn_superadmin(client)
    tok, acc, _ = make_owner(client, "num@corp.com", "Numco")
    h = auth(tok)
    pid = client.post(f"/api/accounts/{acc}/protocols", json={"title": "Batch"}, headers=h) \
        .get_json()["protocol"]["id"]
    for sec, title in [("Preparation", "Gown"), ("Preparation", "Sanitize"), ("Processing", "Thaw")]:
        client.post(f"/api/accounts/{acc}/protocols/{pid}/steps",
                    json={"section": sec, "title": title}, headers=h)
    steps = client.get(f"/api/accounts/{acc}/protocols/{pid}", headers=h).get_json()["protocol"]["steps"]
    assert [s["display_number"] for s in steps] == ["1.1", "1.2", "2.1"]
