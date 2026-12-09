"""dseo coverage - every sellable item must map to a page."""

import csv
import json

from doddle_seo.coverage import coverage_envelope


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return str(path)


def inv(tmp_path, rows, fields=("name",)):
    return write_csv(tmp_path / "inventory.csv", [dict(zip(fields, r)) for r in rows], fields)


def ledger(tmp_path, rows):
    return write_csv(tmp_path / "ledger.csv", rows, ("name", "status", "target", "reason", "priority"))


def test_every_item_covered_passes_gate(tmp_path):
    i = inv(tmp_path, [("Crm software",), ("Pricing",), ("Onboarding",)])
    l = ledger(tmp_path, [
        {"name": "crm software", "status": "dedicated", "target": "/crm", "reason": "", "priority": "P1"},
        {"name": "pricing", "status": "dedicated", "target": "/pricing", "reason": "", "priority": "P1"},
        {"name": "onboarding", "status": "merged", "target": "/services", "reason": "section", "priority": "P2"},
    ])
    env = coverage_envelope(i, l)
    assert env["ok"] is True
    assert env["gate"]["passed"] is True
    assert env["summary"]["items"] == 3
    assert env["summary"]["dedicated"] == 2 and env["summary"]["merged"] == 1
    assert env["summary"]["unaccounted"] == 0


def test_an_item_without_a_ledger_row_fails_the_gate(tmp_path):
    i = inv(tmp_path, [("Crm software",), ("Manali tour",)])
    l = ledger(tmp_path, [
        {"name": "crm software", "status": "dedicated", "target": "/crm", "reason": "", "priority": "P1"},
    ])
    env = coverage_envelope(i, l)
    assert env["gate"]["passed"] is False
    assert env["summary"]["unaccounted"] == 1
    assert any(f["id"] == "coverage.unaccounted" for f in env["findings"])
    assert "Manali tour" in env["findings"][0]["detail"]


def test_one_merged_page_can_cover_many_items(tmp_path):
    i = inv(tmp_path, [("Manali 3 days",), ("Manali 5 days",), ("Manali 7 days",)])
    l = ledger(tmp_path, [
        {"name": "manali 3 days|manali 5 days|manali 7 days", "status": "merged",
         "target": "/tours/manali", "reason": "same intent", "priority": "P2"},
    ])
    env = coverage_envelope(i, l)
    assert env["gate"]["passed"] is True
    assert env["summary"]["merged"] == 3
    assert env["summary"]["unaccounted"] == 0
    assert any(f["id"] == "coverage.shared_pages" for f in env["findings"])


def test_match_by_handle_and_target_slug(tmp_path):
    i = inv(tmp_path, [("ceramic-mug",)], fields=("handle",))
    l = ledger(tmp_path, [
        {"name": "A different display name", "status": "dedicated",
         "target": "https://shop.example/products/ceramic-mug", "reason": "", "priority": "P1"},
    ])
    env = coverage_envelope(i, l)
    assert env["summary"]["unaccounted"] == 0
    assert env["gate"]["passed"] is True


def test_invalid_status_is_pending_not_silently_covered(tmp_path):
    i = inv(tmp_path, [("Crm software",)])
    l = ledger(tmp_path, [
        {"name": "crm software", "status": "excluded", "target": "", "reason": "old", "priority": ""},
    ])
    env = coverage_envelope(i, l)
    assert env["gate"]["passed"] is False
    assert env["summary"]["invalid_status"] == ["crm software: excluded"]
    assert env["summary"]["pending"] == 1


def test_merged_without_a_target_is_pending(tmp_path):
    i = inv(tmp_path, [("Crm software",)])
    l = ledger(tmp_path, [
        {"name": "crm software", "status": "merged", "target": "", "reason": "", "priority": ""},
    ])
    env = coverage_envelope(i, l)
    assert env["gate"]["passed"] is False
    assert env["summary"]["merged_without_target"] == ["crm software"]


def test_orphan_ledger_rows_are_reported(tmp_path):
    i = inv(tmp_path, [("Crm software",)])
    l = ledger(tmp_path, [
        {"name": "crm software", "status": "dedicated", "target": "/crm", "reason": "", "priority": "P1"},
        {"name": "a retired product", "status": "dedicated", "target": "/old", "reason": "", "priority": ""},
    ])
    env = coverage_envelope(i, l)
    assert env["summary"]["orphan_rows"] == 1
    assert any(f["id"] == "coverage.orphan_rows" for f in env["findings"])
    assert env["gate"]["passed"] is True


def test_json_inventory_accepts_a_products_array(tmp_path):
    path = tmp_path / "inv.json"
    path.write_text(json.dumps({"products": [{"title": "Mug"}, {"handle": "tea-pot"}]}))
    l = ledger(tmp_path, [
        {"name": "mug", "status": "dedicated", "target": "/mug", "reason": "", "priority": ""},
        {"name": "tea-pot", "status": "dedicated", "target": "/teapot", "reason": "", "priority": ""},
    ])
    env = coverage_envelope(str(path), l)
    assert env["summary"]["items"] == 2
    assert env["gate"]["passed"] is True


def test_csv_inventory_with_title_column(tmp_path):
    i = inv(tmp_path, [("Ceramic Mug",)], fields=("title",))
    l = ledger(tmp_path, [
        {"name": "ceramic mug", "status": "dedicated", "target": "/mug", "reason": "", "priority": ""},
    ])
    assert coverage_envelope(i, l)["gate"]["passed"] is True


def test_empty_inventory_does_not_pass(tmp_path):
    i = inv(tmp_path, [])
    l = ledger(tmp_path, [
        {"name": "x", "status": "dedicated", "target": "/x", "reason": "", "priority": ""},
    ])
    env = coverage_envelope(i, l)
    assert env["gate"]["passed"] is False
    assert any(f["id"] == "coverage.empty_inventory" for f in env["findings"])


def test_missing_inventory_is_an_error_envelope(tmp_path):
    l = ledger(tmp_path, [])
    env = coverage_envelope(str(tmp_path / "nope.csv"), l)
    assert env["ok"] is False
    assert env["error"]["hint"]


def test_cli_exit_code_follows_the_gate(tmp_path, capsys):
    from doddle_seo import cli
    i = inv(tmp_path, [("A",), ("B",)])
    l = ledger(tmp_path, [
        {"name": "a", "status": "dedicated", "target": "/a", "reason": "", "priority": ""},
    ])
    assert cli.main(["coverage", i, l, "--json"]) == 1
    out = json.loads(capsys.readouterr().out)
    assert out["gate"]["passed"] is False

    l2 = ledger(tmp_path, [
        {"name": "a", "status": "dedicated", "target": "/a", "reason": "", "priority": ""},
        {"name": "b", "status": "dedicated", "target": "/b", "reason": "", "priority": ""},
    ])
    assert cli.main(["coverage", i, l2, "--json"]) == 0
