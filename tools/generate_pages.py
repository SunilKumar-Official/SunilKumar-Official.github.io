"""Generate the multi-page static site from _templates/ + _content/.

Usage: python3 tools/generate_pages.py
Run after editing _templates/, _content/, or the PAGES list below.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "_templates"
CONTENT = ROOT / "_content"

# (route, content fragment path relative to _content/, page title, meta description)
# route "" is the site root (writes to index.html, not a subfolder).
PAGES = [
    ("", "home.html",
     "Sunil Kumar | Problem solver · Data and AI",
     "Sunil Kumar solves problems, whatever the field. A portfolio of problems solved with data and AI, and the journey behind it."),
    ("about", "about.html",
     "About | Sunil Kumar",
     "How Sunil Kumar works with data, and where Sunil is headed next."),
    ("contact", "contact.html",
     "Contact | Sunil Kumar",
     "Get in touch with Sunil Kumar on LinkedIn or GitHub."),
    ("experience", "experience.html",
     "Journey | Sunil Kumar",
     "Sunil Kumar's journey from customer service to data platforms, told through the problems along the way."),
    ("projects", "projects-index.html",
     "Work | Sunil Kumar",
     "Problems Sunil Kumar has solved: untrusted data, work done by hand, and responsible AI integration."),
    ("projects/workforce-planning-platform", "case-studies/workforce-planning-platform.html",
     "Workforce Management Platform | Sunil Kumar",
     "Case study: a workforce management demo on synthetic data and a forecasting service in production."),
    ("projects/daily-kpi-email-report", "case-studies/daily-kpi-email-report.html",
     "Daily KPI Email Report | Sunil Kumar",
     "Case study: a daily contact-centre KPI report built from status and call logs and delivered as an email."),
    ("projects/kpi-scoring-pipeline", "case-studies/kpi-scoring-pipeline.html",
     "KPI Scoring Pipeline | Sunil Kumar",
     "Case study: standardizing a fragmented KPI methodology into one automated scoring pipeline."),
    ("projects/customer-support-data-platform", "case-studies/customer-support-data-platform.html",
     "Customer Support Data Platform | Sunil Kumar",
     "Case study: a three-stage Dagster data pipeline, a production incident, and a measured reliability fix."),
    ("projects/data-quality-checks-pipeline", "case-studies/data-quality-checks-pipeline.html",
     "Data Quality Checks Pipeline | Sunil Kumar",
     "Case study: a personal project running config-driven data quality checks, tested on SQLite."),
    ("projects/conversation-intelligence-platform", "case-studies/conversation-intelligence-platform.html",
     "Conversation Intelligence Platform | Sunil Kumar",
     "Case study: a deterministic conversation-analytics pipeline and a rigorously evaluated local LLM analysis layer."),
    ("projects/small-model-quality-review", "case-studies/small-model-quality-review.html",
     "Testing a Small Model for Quality Review | Sunil Kumar",
     "Case study: testing whether a small model could learn human quality review judgments, and recommending against it."),
]

# Which chapter of the Journey page each case study supports.
CHAPTERS = {
    "customer-support-data-platform": ("why", "Asking why"),
    "conversation-intelligence-platform": ("why", "Asking why"),
    "workforce-planning-platform": ("time", "Giving time back"),
    "kpi-scoring-pipeline": ("time", "Giving time back"),
    "small-model-quality-review": ("judgement", "What I tried"),
    "daily-kpi-email-report": ("judgement", "What I tried"),
    "data-quality-checks-pipeline": ("judgement", "What I tried"),
}

# Primary navigation. Home is reached through the wordmark, so it is not listed here.
NAV_ITEMS = [
    ("projects", "Work"),
    ("experience", "Journey"),
    ("about", "About"),
    ("contact", "Contact"),
]


def read(path):
    return path.read_text(encoding="utf-8")


def nav_html(route, items=None, indent="    "):
    active_section = route.split("/")[0]
    links = []
    for item_route, label in (items if items is not None else NAV_ITEMS):
        item_section = item_route.split("/")[0]
        on = ' class="on" aria-current="page"' if (item_section and item_section == active_section) or (not item_route and not route) else ""
        href = "/" if item_route == "" else f"/{item_route}/"
        links.append(f'{indent}<a href="{href}"{on}>{label}</a>')
    return "\n".join(links)


def rail_html(route):
    """The dots on the left rail: one per main page (Home plus the primary nav), the current one ringed.
    Pages outside that set (testimonials, posts) ring none. The dots duplicate the primary nav for
    pointer users, so they are skipped by keyboard and screen readers."""
    section = route.split("/")[0]
    dots = []
    for item_route, label in [("", "Home")] + NAV_ITEMS:
        on = (item_route == "" and not route) or (item_route != "" and item_route == section)
        href = "/" if item_route == "" else f"/{item_route}/"
        cls = ' class="on"' if on else ""
        dots.append(f'  <a href="{href}"{cls} data-label="{label}" tabindex="-1" aria-hidden="true"><i></i></a>')
    return "\n".join(dots)


def body_class(route):
    return "home" if not route else "page-" + route.split("/")[0]


SITE = "https://sunilkumar-official.github.io/"

# Visitor tracking (GoatCounter: no cookies). Set this to the site code from goatcounter.com
# (the "xyz" in xyz.goatcounter.com) to switch tracking on; leave it empty to turn it off.
GOATCOUNTER_CODE = "sunilkumar"

# Outreach links carry ?ref=<person>. The canonical link would otherwise make GoatCounter record
# the bare path, so the path is set here: the ref is kept for the rest of the visit, which shows
# every page that person opened. Only letters, digits and dashes are kept, at most 60 characters.
ANALYTICS = """<script>
window.goatcounter = {path: function () {
  var r = (new URLSearchParams(location.search).get('ref') || '').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 60);
  try { if (r) { sessionStorage.setItem('gc_ref', r); } else { r = sessionStorage.getItem('gc_ref') || ''; } } catch (e) {}
  return location.pathname + (r ? '?ref=' + r : '');
}};
</script>
<script data-goatcounter="https://{code}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
"""


def analytics_html():
    return ANALYTICS.replace("{code}", GOATCOUNTER_CODE) if GOATCOUNTER_CODE else ""


def render(shell, footer, route, fragment, title, description, noindex=False):
    content = read(CONTENT / fragment)
    chapter = CHAPTERS.get(route.removeprefix("projects/"))
    if chapter:
        link = f'<a class="chapter-link" href="/experience/#{chapter[0]}">&larr; Part of my journey: {chapter[1]}</a>'
        content = content.replace("</header>", link + "</header>", 1)
    url = f"{SITE}{route}/" if route else SITE
    page = (
        shell
        .replace("{{TITLE}}", title)
        .replace("{{DESCRIPTION}}", description)
        .replace("{{URL}}", url)
        .replace("{{BODY_CLASS}}", body_class(route))
        .replace("{{RAIL_DOTS}}", rail_html(route))
        .replace("{{NAV_LINKS}}", nav_html(route))
        .replace("{{MENU_LINKS}}", nav_html(route, [("", "Home")] + NAV_ITEMS))
        .replace("{{CONTENT}}", content)
        .replace("{{FOOTER}}", footer)
        .replace("{{ANALYTICS}}", analytics_html())
    )
    if noindex:  # the 404 page must not claim to be a canonical, indexable URL
        page = page.replace(f'<link rel="canonical" href="{url}">', '<meta name="robots" content="noindex">')
    return page


def main(output_root=None):
    """Generate every page in PAGES, plus 404.html and sitemap.xml. output_root defaults
    to the repo root (real site files) — pass a temp directory in tests so they never
    write into the live, tracked site structure."""
    out_root = Path(output_root) if output_root else ROOT
    shell = read(TEMPLATES / "page_shell.html")
    footer = read(TEMPLATES / "footer.html")
    for route, fragment, title, description in PAGES:
        out_dir = out_root / route if route else out_root
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "index.html"
        out_path.write_text(render(shell, footer, route, fragment, title, description), encoding="utf-8")
        print(f"wrote {out_path}")
    (out_root / "404.html").write_text(
        render(shell, footer, "404", "404.html", "Page not found | Sunil Kumar",
               "This page does not exist.", noindex=True), encoding="utf-8")
    urls = "".join(f"  <url><loc>{SITE}{route}/</loc></url>\n" if route else f"  <url><loc>{SITE}</loc></url>\n"
                   for route, *_ in PAGES)
    (out_root / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + "</urlset>\n", encoding="utf-8")
    print("wrote 404.html and sitemap.xml")


if __name__ == "__main__":
    main()
