from prospect_agent import lite

HOME = """<html><head><title>Sunrise Foods</title>
<meta name="description" content="Sunrise Foods makes biscuits and namkeen for homes across India.">
</head><body>
<a href="/about-us">About</a><a href="/contact">Contact</a><a href="/blog/x">Blog</a>
<a href="https://www.linkedin.com/company/sunrise-foods">in</a>
<p>Sunrise Foods is an FMCG company with a pan india distribution network of 2,500+ distributors
and 3 manufacturing plants. Our biscuit and snack brands reach kirana and modern trade retailers.</p>
<p>Write to sales@sunrisefoods.com or call 011-4567890.</p><script>var x=1;</script></body></html>"""
ABOUT = "<html><body><p>Established in 1985. We serve 18 states with 40+ brands.</p></body></html>"


def fake_fetch(url):
    return {"https://sunrisefoods.com": HOME, "https://sunrisefoods.com/about-us": ABOUT}.get(url.rstrip("/"), "")


def fake_search(q, n=6):
    if "official website" in q:
        return [{"href": "https://www.linkedin.com/company/sunrise"}, {"href": "https://sunrisefoods.com/home"}]
    return [{"title": "Sunrise Foods leadership", "body": "Rahul Mehta, Head of Sales at Sunrise Foods. Anita Rao, Chief Executive Officer"}]


def fake_news(q, n=5):
    return [{"title": "Sunrise Foods announces new plant expansion", "url": "https://news.example/1"},
            {"title": "Sunrise Foods wins award", "url": "https://news.example/2"}]


def test_parse_html_extracts_fields_and_drops_scripts():
    p = lite.parse_html(HOME, "https://sunrisefoods.com")
    assert p["description"].startswith("Sunrise Foods makes biscuits")
    assert "var x" not in p["text"]
    assert p["emails"] == ["sales@sunrisefoods.com"]
    assert p["linkedin"].endswith("company/sunrise-foods")


def test_pick_website_skips_social_and_directories():
    res = [{"href": "https://www.linkedin.com/company/sunrise"}, {"href": "https://sunrisefoods.com/home"}]
    assert lite.pick_website("Sunrise Foods", res) == "https://sunrisefoods.com"
    assert lite.pick_website("Sunrise Foods", [{"href": "https://justdial.com/sunrise"}]) == ""


def test_relevant_links_stays_on_site_and_on_topic():
    links = ["https://sunrisefoods.com/about-us", "https://sunrisefoods.com/blog/x", "https://other.com/about"]
    assert lite.relevant_links(links, "https://sunrisefoods.com") == ["https://sunrisefoods.com/about-us"]


def test_find_people_both_orders():
    out = lite.find_people(["Rahul Mehta, Head of Sales at X", "Chief Executive Officer Anita Rao joined"], "Sunrise Foods")
    assert "Rahul Mehta - Head of Sales" in out
    assert any("Anita Rao" in o for o in out)


def test_score_evidence_gives_no_credit_without_evidence():
    scores, _ = lite.score_evidence("", [])
    assert all(v == 0 for v in scores.values())


def test_full_lite_run_with_fakes():
    r = lite.research_prospect_lite("Sunrise Foods", "", search=fake_search, news=fake_news, fetch=fake_fetch)
    assert not r["error"], r["error"]
    assert r["website"] == "https://sunrisefoods.com"
    assert r["industry"] == "Foods & Beverages"
    assert "2,500+ distributors" in r["company_size"]
    assert r["scores"]["cpg_fit"] >= 6 and r["scores"]["buying_signal"] > 0
    assert r["scores"]["digital_gap"] == 10  # distribution found, no digital keywords
    assert r["tier"] in ("Hot", "Warm") and r["lead_score"] > 4
    assert "sales@sunrisefoods.com" in r["contacts"]
    assert "new plant expansion" in r["outreach_hook"]
    assert "Sunrise Foods" in r["email_subject"] and "Yashasvi" in r["email_body"]
    assert any("Rahul Mehta" in d for d in r["decision_makers"])


def test_unreachable_company_returns_error_not_exception():
    def boom(*a, **k):
        raise ConnectionError("offline")

    r = lite.research_prospect_lite("Nobody", "nobody.invalid", search=boom, news=boom, fetch=boom)
    assert "offline" in r["error"]


def test_search_failures_do_not_break_the_brief(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda s: None)

    def flaky(*a, **k):
        raise RuntimeError("No results found.")

    r = lite.research_prospect_lite("Sunrise Foods", "sunrisefoods.com", search=flaky, news=flaky, fetch=fake_fetch)
    assert r["scores"]["cpg_fit"] > 0 and r["industry"] == "Foods & Beverages"  # website text still used
    assert "error" in r and r["error"] == ""
