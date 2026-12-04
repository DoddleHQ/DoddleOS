"""LocalBusiness recommended-property checks in dseo schema."""

import json

from doddle_seo import schema

SIX = [
    "telephone", "geo", "openingHoursSpecification",
    "priceRange", "sameAs", "areaServed",
]


def _block(node):
    return [json.dumps({"@context": "https://schema.org", **node})]


def _local_warnings(report):
    return [w for w in report.warnings if w.startswith("LocalBusiness missing")]


def test_minimal_dentist_gets_the_six_recommended_warnings():
    report = schema.analyze(_block({
        "@type": "Dentist", "name": "Example Care", "address": {"streetAddress": "1 Main St"},
    }))
    assert report.errors == []
    assert _local_warnings(report) == [
        f"LocalBusiness missing recommended property: {p}" for p in SIX
    ]
    assert report.types == ["Dentist"]  # the inferred base type is not reported as markup


def test_all_recommended_properties_present_means_no_warning():
    report = schema.analyze(_block({
        "@type": "Dentist", "name": "Example Care", "address": {"streetAddress": "1 Main St"},
        "telephone": "+1 555 0100",
        "geo": {"latitude": 1.0, "longitude": 2.0},
        "openingHoursSpecification": [{"dayOfWeek": "Monday", "opens": "09:00", "closes": "17:00"}],
        "priceRange": "$$",
        "sameAs": ["https://example.com/profile"],
        "areaServed": "Example Town",
    }))
    assert report.errors == []
    assert _local_warnings(report) == []


def test_explicit_localbusiness_type_also_gets_the_warnings():
    report = schema.analyze(_block({
        "@type": "LocalBusiness", "name": "Example Shop", "address": {},
    }))
    assert _local_warnings(report) == [
        f"LocalBusiness missing recommended property: {p}" for p in SIX
    ]


def test_subtype_in_a_graph_is_picked_up_without_an_invented_type():
    report = schema.analyze(_block({
        "@graph": [
            {"@type": "Restaurant", "name": "Example Cafe", "address": {}},
            {"@type": "WebSite", "url": "https://example.com"},
        ],
    }))
    assert len(_local_warnings(report)) == 6
    assert report.types == ["Restaurant", "WebSite"]


def test_required_address_is_still_an_error_not_a_warning():
    report = schema.analyze(_block({"@type": "Dentist", "name": "Example Care"}))
    assert any(e["message"] == "missing required property: address" for e in report.errors)
    assert len(_local_warnings(report)) == 6


def test_multi_type_node_does_not_duplicate_warnings():
    report = schema.analyze(_block({
        "@type": ["LocalBusiness", "Dentist"], "name": "Example Care", "address": {},
    }))
    for prop in SIX:
        assert _local_warnings(report).count(
            f"LocalBusiness missing recommended property: {prop}"
        ) == 1


def test_other_types_keep_their_own_recommended_checks():
    report = schema.analyze(_block({
        "@type": "Article", "headline": "A", "author": "B", "datePublished": "2026-01-01",
    }))
    assert _local_warnings(report) == []
    assert any(w.startswith("Article missing recommended property:") for w in report.warnings)


def test_checks_are_presence_only_empty_values_are_not_a_warning():
    report = schema.analyze(_block({
        "@type": "Dentist", "name": "Example Care", "address": {},
        "telephone": "", "geo": None, "sameAs": [],
    }))
    assert _local_warnings(report) == [
        f"LocalBusiness missing recommended property: {p}"
        for p in SIX if p not in {"telephone", "geo", "sameAs"}
    ]
