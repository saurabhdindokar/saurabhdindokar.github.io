"""Static site builder: renders every page from tools/site/content.json + the data below.
Usage: python -I tools/site/build.py
Plain HTML output, no inline scripts or styles (strict CSP), shared CSS/JS in assets/.
"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(HERE))
C = json.load(open(os.path.join(HERE, "content.json"), encoding="utf-8"))
SITE = "https://saurabhdindokar.github.io/"
TODAY = "2026-12-30"
SOCIAL = "assets/social/portfolio-2026.png"
E = lambda s: html.escape(s, quote=True)
PAGES = []  # for the sitemap

CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
       "connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'; upgrade-insecure-requests")

LABEL = {"pro": ("Professional work", "chip-pro"), "lab": ("Self-built lab", "chip-lab"),
         "ref": ("Reference design (not deployed)", "chip-ref"), "learn": ("Learning now", "chip-learn")}
STATUS = {"done": ("Completed", "chip-done"), "rollout": ("Rollout in progress", "chip-rollout"),
          "progress": ("In progress", "chip-progress")}
def chip(key, table=LABEL):
    t, c = table[key]
    return f'<span class="chip {c}">{t}</span>'

VIEWS = [
    ("devops", "DevOps", "Releases that depend on manual steps and tribal knowledge.",
     "I make build, test and release steps repeatable and visible, with reusable pipeline parts and automated dependency updates.",
     ["GitLab CI/CD", "Jenkins", "Docker", "Terraform", "Ansible", "Renovate"]),
    ("platform", "Platform", "Every team rebuilds the same delivery plumbing.",
     "I build shared, tested building blocks so teams can go from Git to production on one paved path.",
     ["Kubernetes", "Amazon EKS", "Argo CD", "Helm", "Reusable CI components"]),
    ("sre", "SRE", "Failures that nobody has practised recovering from.",
     "I focus on health signals, tested recovery and clear runbooks, so incidents are shorter and calmer.",
     ["Prometheus", "Grafana", "CloudWatch", "Health probes", "Runbooks", "Restore tests"]),
    ("aiops", "AIOps", "Too many alerts and too little context during an incident.",
     "I am learning how metrics, logs and events can be grouped and summarised, with a human approving every action.",
     ["Metrics, logs and events", "Anomaly detection (learning)", "Alert grouping (learning)"]),
    ("arch", "Solution Architecture", "Designs that ignore security, cost and failure modes until production.",
     "I design with network boundaries, least privilege, cost guardrails and written decisions from the start.",
     ["AWS VPC", "IAM", "AWS Organizations", "draw.io", "Decision records"]),
]
VIEW_NAME = {v[0]: v[1] for v in VIEWS}

# ---------------- KSB Tech work: only the facts provided by Saurabh ----------------
KSB = [
    dict(id="restore", status="done", title="Database backup and restore",
         short="Planned and ran MongoDB restore tests, then wrote the restore policy and runbook.",
         problem="Backups are only useful if they restore correctly. Each kind of restore needed a tested, written path.",
         did=["Planned and ran restore tests for MongoDB: collection, database, point-in-time, full cluster and overwrite.",
              "Checked each result by comparing document counts and indexes.",
              "Found that time-series data needs a different restore path, then designed and tested one.",
              "Wrote the restore policy and runbook, and trained the development team."],
         result="Every listed restore type has been tested, time-series data has its own tested path, the restore policy and runbook are written, and the development team is trained.",
         learned="A restore job that finishes is not proof by itself; comparing document counts and indexes is. Some data, such as time-series collections, needs its own restore path.",
         diagram=("platform-work-restore-test-flow", "Restore test flow: plan, restore, compare counts and indexes, record, with a separate time-series path")),
    dict(id="quality-gate", status="done", title="Code quality gate for merge requests",
         short="A reusable GitLab CI quality check: one linter per language, judging only new code.",
         problem="Teams need the same code checks on every merge request, without being blocked by problems in old code.",
         did=["Built a reusable quality check for merge requests with GitLab CI.",
              "Used one linter per language; the check judges only new code.",
              "It starts as advice and can be enforced later.",
              "Tested it with parallel pipelines and documented it."],
         result="Documented and ready to demo. Team rollout comes next.",
         learned="Starting as advice and judging only new code lets a team adopt the gate without first fixing all existing code."),
    dict(id="docker-session", status="done", title="Knowledge sharing: Docker session",
         short="Ran a Docker session for colleagues.", did=["Ran a Docker session for colleagues."], result="Session delivered."),
    dict(id="dependency-automation", status="rollout", title="Central dependency automation",
         short="One nightly Renovate service with shared rules, rate limits, a waiting period and automatic security fixes.",
         problem="Keeping dependencies current one repository at a time is slow and uneven.",
         did=["Built one nightly Renovate service with shared rules.",
              "Added rate limits and a waiting period for new releases.",
              "Turned on automatic security fixes."],
         result="Rolling out in waves.",
         diagram=("platform-work-quality-gate-dependency-updates", "Merge request flow with the quality gate, and central dependency updates that go through the same checks")),
    dict(id="ops-readiness", status="progress", title="Operations readiness",
         short="Runbooks and documentation for stability, availability and maintainability.",
         did=["Writing runbooks and documentation for stability, availability and maintainability."], result="In progress."),
    dict(id="observability", status="progress", title="Observability",
         short="Learning the current dashboards and designing a simple health overview.",
         did=["Learning the current dashboards.", "Designing a simple health overview."], result="In progress."),
    dict(id="k8s-health", status="progress", title="Kubernetes health",
         short="Supporting the liveness and readiness probe work.", did=["Supporting the liveness and readiness probe work."], result="In progress."),
    dict(id="gitops", status="progress", title="GitOps",
         short="Supporting Argo CD deployments and rollback planning.", did=["Supporting Argo CD deployments and rollback planning."], result="In progress."),
    dict(id="k8s-session", status="progress", title="Knowledge sharing: Kubernetes overview",
         short="Preparing a Kubernetes overview session.", did=["Preparing a Kubernetes overview session for colleagues."], result="In progress."),
]

INCIDENTS = [
    ("Kubernetes deployment issue", "Investigated rollout status, pod events, logs, configuration and health probes; restored a stable release path and documented validation and rollback steps."),
    ("Storage lifecycle recovery", "Reviewed backup, snapshot, retention and restore requirements; captured recovery checks and operational ownership for support teams."),
    ("Service startup failure", "Validated process state, dependencies, ports, service logs and health endpoints; corrected startup handling and improved readiness visibility."),
    ("Pipeline rollback", "Compared release evidence, image and configuration changes, selected the safest rollback path, validated service recovery and improved deployment controls."),
    ("SSL and endpoint validation", "Reviewed certificate, hostname, routing and web-server configuration; validated the complete request path after controlled updates."),
    ("Monitoring and troubleshooting", "Correlated CloudWatch, Prometheus, Grafana, application logs and platform events to identify failure domains and support root-cause analysis."),
]

# ---------------- page shell ----------------
NAV = [("Home", "index.html"), ("KSB Tech work", "platform-work/index.html"), ("Projects", "index.html#projects"),
       ("Golden path", "golden-path/index.html"), ("SRE", "sre/index.html"), ("AIOps", "aiops/index.html"),
       ("Decisions", "decisions/index.html")]

def rel_of(path):
    return "../" * path.count("/")

def url_of(path):
    return SITE + (path[:-10] if path.endswith("index.html") else path)

def shell(path, title, desc, body, schema=None, hero_js=False):
    rel = rel_of(path)
    nav = "".join(
        f'<li><a href="{rel}{h}"{" aria-current=\"page\"" if h == path else ""}>{E(t)}</a></li>' for t, h in NAV)
    ld = json.dumps(schema or {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": url_of(path),
                               "author": {"@type": "Person", "name": "Saurabh Dindokar", "url": SITE}}, ensure_ascii=False)
    full_title = title if path == "index.html" else f"{title} | Saurabh Dindokar"
    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="{CSP}">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{E(full_title)}</title>
  <meta name="description" content="{E(desc)}">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#0b1120">
  <link rel="canonical" href="{url_of(path)}">
  <link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="{rel}assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{rel}assets/css/site.css?v=20261230">
  <link rel="stylesheet" href="{rel}assets/css/cosmos.css">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Saurabh Dindokar · Platform Engineering">
  <meta property="og:title" content="{E(full_title)}">
  <meta property="og:description" content="{E(desc)}">
  <meta property="og:url" content="{url_of(path)}">
  <meta property="og:image" content="{SITE}{SOCIAL}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{E(full_title)}">
  <meta name="twitter:description" content="{E(desc)}">
  <meta name="twitter:image" content="{SITE}{SOCIAL}">
  <script type="application/ld+json">{ld}</script>
  <script defer src="{rel}assets/js/site.js?v=20261230"></script>
  <script type="module" src="{rel}assets/3d/cosmos.js"></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="wrap nav-row">
      <a class="brand" href="{rel}index.html"><span class="brand-mark" aria-hidden="true">SD</span><span>Saurabh Dindokar</span></a>
      <button class="nav-toggle" id="navToggle" type="button" aria-expanded="false" aria-controls="navLinks">Menu</button>
      <nav aria-label="Main"><ul class="nav-links" id="navLinks">{nav}</ul></nav>
    </div>
  </header>
  <main id="main">
{body}
  </main>
  <footer class="site-footer">
    <div class="wrap footer-row">
      <span>&copy; 2026 Saurabh Dindokar · Platform Engineer at KSB Tech · Pune, India</span>
      <span><a href="https://github.com/saurabhdindokar" rel="me">GitHub</a> · <a href="https://www.linkedin.com/in/saurabhdindokar/" rel="me">LinkedIn</a> · <a href="mailto:sirdindokar@gmail.com">Email</a> · <a href="{rel}site-readme.html">About this site</a></span>
    </div>
  </footer>
</body>
</html>
"""
    os.makedirs(os.path.dirname(os.path.join(R, path)) or R, exist_ok=True)
    with open(os.path.join(R, path), "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    PAGES.append(path)

def svg_size(name):
    t = open(os.path.join(R, "assets", "diagrams", name + ".svg"), encoding="utf-8").read(600)
    w, h = re.search(r'width="(\d+)px"', t), re.search(r'height="(\d+)px"', t)
    return (w.group(1), h.group(1)) if w and h else ("1200", "700")

def figure(rel, name, alt, caption="Architecture diagram"):
    w, h = svg_size(name)
    return (f'<figure class="diagram"><a class="zoom" href="{rel}assets/diagrams/{name}.svg" aria-label="Open the full-size diagram: {E(alt)}">'
            f'<img src="{rel}assets/diagrams/{name}.svg" alt="{E(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"></a>'
            f'<figcaption><span>{E(caption)}. Drawn in draw.io with official AWS and Kubernetes icons.</span>'
            f'<span class="phone-hint">Tap the diagram to open it full size.</span>'
            f'<a href="{rel}assets/diagrams/{name}.drawio" download>Download the editable draw.io file</a></figcaption></figure>')

def doc_section(sid, title, inner, wide=False):
    cls = "wrap" if wide else "wrap"
    head = f'<div class="read"><h2>{E(title)}</h2></div>' if wide else ""
    content = f'{head}{inner}' if wide else f'<div class="read"><h2>{E(title)}</h2>{inner}</div>'
    return f'<section class="doc-section" id="{sid}" aria-labelledby="{sid}-h"><div class="{cls}">{content}</div></section>'.replace(
        f"<h2>{E(title)}</h2>", f'<h2 id="{sid}-h">{E(title)}</h2>', 1)

def page_nav(items):
    return '<ul class="page-nav" aria-label="On this page">' + "".join(f'<li><a href="#{i}">{E(t)}</a></li>' for i, t in items) + "</ul>"

def text(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()

def sentences(fragment):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text(fragment)) if s.strip()]

def ul(items):
    return "<ul>" + "".join(f"<li>{E(i)}</li>" for i in items) + "</ul>"

def crumbs(rel, items):
    return '<p class="crumbs">' + " / ".join(f'<a href="{rel}{h}">{E(t)}</a>' if h else E(t) for t, h in items) + "</p>"

# ---------------- entries for lists and filters ----------------
VIEWMAP = {
    "project-pocs/01-smart-building-eks-migration-poc.html": "platform",
    "project-pocs/02-smart-building-cicd-modernization-poc.html": "devops",
    "project-pocs/03-smart-building-monitoring-backup-poc.html": "sre",
    "project-pocs/04-iot-healthcare-ecs-migration-poc.html": "platform arch",
    "project-pocs/05-fitness-wellness-windows-iis-poc.html": "devops",
    "project-pocs/06-enterprise-automation-iac-monitoring-poc.html": "devops",
    "project-pocs/07-digital-media-kubernetes-monitoring-poc.html": "sre",
    "independent-projects/01-secure-multi-az-vpc.html": "arch",
    "independent-projects/02-three-tier-aws-platform.html": "arch",
    "independent-projects/03-ecs-fargate-platform.html": "platform devops",
    "independent-projects/04-private-eks-platform.html": "platform",
    "independent-projects/05-serverless-event-platform.html": "sre arch",
    "independent-projects/06-iam-governance.html": "arch",
    "independent-projects/07-landing-zone-blueprint.html": "arch",
    "personal-projects/farmer-buddy/index.html": "devops",
}
ENTRIES = [dict(href="platform-work/index.html", num="KSB", title="Platform work at KSB Tech", sub="August 2026 to now",
                summary="Tested database restore, a reusable merge request quality gate, central dependency automation and operations readiness.",
                tags=["GitLab CI", "Renovate", "MongoDB", "Argo CD"], label="pro", views="devops platform sre")]
for href, card in C["cards"].items():
    ENTRIES.append(dict(href=href, num=card["num"], title=card["title"], sub=card["sub"], summary=card["summary"],
                        tags=card["tags"][:4], label="pro" if href.startswith("project-pocs") else "lab", views=VIEWMAP[href]))
ENTRIES += [
    dict(href="golden-path/index.html", num="REF", title="Platform golden path", sub="Git to production",
         summary="Reusable CI, quality gate, GitOps, health probes, backups and observability on one paved path.",
         tags=["GitLab CI", "Argo CD", "Kubernetes"], label="ref", views="platform devops"),
    dict(href="sre/index.html", num="REF", title="SRE practice", sub="SLIs, SLOs and incidents",
         summary="Example SLIs and SLOs, an error budget policy, alert design, incident flow and a postmortem template.",
         tags=["SLO", "Error budget", "Postmortem"], label="ref", views="sre"),
    dict(href="aiops/index.html", num="REF", title="AI-assisted operations", sub="Signals to approved action",
         summary="Metrics, logs and events to anomaly detection, alert grouping and an AI summary that a human approves.",
         tags=["AIOps", "Runbooks", "Audit log"], label="ref", views="aiops"),
    dict(href="decisions/index.html", num="ADR", title="Architecture decision records", sub="Three decisions from my labs",
         summary="Systems Manager instead of SSH, NAT Gateway off by default, and SQS buffering with a dead-letter queue.",
         tags=["ADR", "AWS", "Trade-offs"], label="lab", views="arch"),
]
EBY = {e["href"]: e for e in ENTRIES}

def prow(e, rel):
    labels = chip(e["label"]) + (chip("learn") if e["href"].startswith("aiops") else "")
    tags = "".join(f"<li>{E(t)}</li>" for t in e["tags"])
    return (f'<li data-views="{e["views"]}"><a class="prow" href="{rel}{e["href"]}"><span class="pmeta"><span class="pnum">{E(e["num"])}</span>'
            f'<span class="chip-row">{labels}</span></span><div><span class="ptitle">{E(e["title"])}</span>'
            f'<span class="psub">{E(e["sub"])}</span><p class="psub psum">{E(e["summary"])}</p>'
            f'<ul class="tags ptags" aria-label="Tools">{tags}</ul></div></a></li>')

# ---------------- home ----------------
def home():
    rel = ""
    logos = ["aws", "kubernetes", "docker", "terraform", "ansible", "helm", "argo", "gitlab", "github", "jenkins",
             "renovate", "prometheus", "grafana", "elasticsearch", "mongodb", "linux", "nginx", "git"]
    fallback = "".join(f'<li><img src="assets/logos/{l}.svg" alt="{E(l.capitalize())}" width="30" height="30"></li>' for l in logos)
    groups = ""
    for st in ("done", "rollout", "progress"):
        items = [k for k in KSB if k["status"] == st]
        rows = "".join(f'<details class="acc"><summary>{E(k["title"])}</summary><div class="acc-body"><p>{E(k["short"])}</p>'
                       f'<p><a href="platform-work/index.html#{k["id"]}">Read more about {E(k["title"].lower())}</a></p></div></details>' for k in items)
        groups += f'<div class="status-group"><h3>{chip(st, STATUS)} <span class="muted">{len(items)} item{"s" if len(items) != 1 else ""}</span></h3>{rows}</div>'
    tabs = "".join(f'<button class="view-tab" type="button" data-view-tab="{v[0]}" aria-pressed="false">{E(v[1])}</button>' for v in VIEWS)
    panels = ""
    for vid, name, problem, solve, tools in VIEWS:
        rel_entries = [e for e in ENTRIES if vid in e["views"].split()]
        links = "".join(f'<li><a href="{e["href"]}">{E(e["title"])}</a> {chip(e["label"])}</li>' for e in rel_entries[:6])
        panels += (f'<div class="view-panel" data-view-panel="{vid}" id="view-{vid}"><div><p class="eyebrow">{E(name)} view</p>'
                   f'<h3>{E(problem)}</h3><p class="problem">{E(solve)}</p><h4>Tools</h4><ul class="tags">'
                   + "".join(f"<li>{E(t)}</li>" for t in tools) + f'</ul></div><div><h4>Related work</h4><ul class="links">{links}</ul>'
                   f'<button class="btn btn-ghost" type="button" data-show-projects="{vid}">Show only {E(name)} work in the list</button></div></div>')
    filters = '<button class="view-tab" type="button" data-filter="all" aria-pressed="true">All</button>' + "".join(
        f'<button class="view-tab" type="button" data-filter="{v[0]}" aria-pressed="false">{E(v[1])}</button>' for v in VIEWS)
    plist = "".join(prow(e, rel) for e in ENTRIES)
    incidents = "".join(f'<details class="acc"><summary>{E(t)}</summary><div class="acc-body"><p>{E(d)}</p></div></details>' for t, d in INCIDENTS)
    feat = EBY["project-pocs/01-smart-building-eks-migration-poc.html"]
    HERO = open(os.path.join(HERE, "hero.html"), encoding="utf-8").read().rstrip("\n")  # finished theme hero, inserted unchanged
    body = f"""
{HERO}

    <section class="section" id="ksb" aria-labelledby="ksb-h">
      <div class="wrap">
        <div class="section-head"><p class="eyebrow">Now · August 2026 to now</p><h2 id="ksb-h">Platform work at KSB Tech</h2>
          <p>Work on a cloud platform, grouped by status. Internal names, systems and figures are left out on purpose.</p></div>
        <div class="status-groups">{groups}</div>
        <p><a class="btn btn-ghost" href="platform-work/index.html">Problem, approach, result and lessons for each item</a></p>
      </div>
    </section>

    <section class="section" id="views" aria-labelledby="views-h">
      <div class="wrap">
        <div class="section-head"><p class="eyebrow">Five views</p><h2 id="views-h">One platform engineer, five ways to look at the work</h2>
          <p>Choose a view to see the problem I solve, the tools and the related work. It also filters the project list below.</p></div>
        <div class="view-tabs" role="group" aria-label="Choose a view">{tabs}</div>
        {panels}
      </div>
    </section>

    <section class="section" id="featured" aria-labelledby="feat-h">
      <div class="wrap">
        <div class="section-head"><p class="eyebrow">Featured case study</p><h2 id="feat-h">{E(feat["title"])}</h2></div>
        <div class="featured">
          <a class="thumb" href="{feat["href"]}"><img src="assets/diagrams/project-01-smart-building-eks-migration.svg" alt="EKS migration architecture: Route 53, load balancer, EKS in private subnets, Jenkins, ECR and Argo CD" width="{svg_size("project-01-smart-building-eks-migration")[0]}" height="{svg_size("project-01-smart-building-eks-migration")[1]}" loading="lazy"></a>
          <div><div class="chip-row">{chip("pro")}</div><p class="muted">{E(feat["sub"])}</p><p>{E(feat["summary"])}</p>
            <div class="btn-row"><a class="btn btn-primary" href="{feat["href"]}">Read the case study</a><a class="btn btn-ghost" href="project-pocs/downloads/01-smart-building-eks-migration-poc.pdf">PDF</a></div></div>
        </div>
      </div>
    </section>

    <section class="section" id="projects" aria-labelledby="proj-h">
      <div class="wrap">
        <div class="section-head"><p class="eyebrow">All work</p><h2 id="proj-h">Projects, labs and reference designs</h2>
          <p>Every item is labelled: professional work, self-built lab, reference design (not deployed) or learning now.</p></div>
        <div class="filter-row" role="group" aria-label="Filter projects by view"><span class="label">Filter:</span>{filters}</div>
        <p class="muted" id="filterStatus" aria-live="polite"></p>
        <ul class="plist">{plist}</ul>
      </div>
    </section>

    <section class="section" id="incidents" aria-labelledby="inc-h">
      <div class="wrap split">
        <div class="section-head"><p class="eyebrow">Production operations</p><h2 id="inc-h">Incident experience</h2>
          <p>Situations I have handled through investigation, recovery, validation, documentation and preventive action.</p></div>
        <div>{incidents}</div>
      </div>
    </section>

    <section class="section" id="experience" aria-labelledby="exp-h">
      <div class="wrap split">
        <div class="section-head"><p class="eyebrow">Experience</p><h2 id="exp-h">Career</h2></div>
        <ol class="timeline">
          <li><time>August 2026 – present</time><h3>Platform Engineer, KSB Tech</h3><p>Platform engineering on a cloud platform: tested database restore, a reusable merge request quality gate, central dependency automation and operations readiness.</p></li>
          <li><time>Recognition</time><h3>AWS certification and awards</h3><p>Earned AWS certifications and received Best Performer, Best Mentor and Best Team Lead recognition.</p></li>
          <li><time>AWS delivery</time><h3>AWS DevOps delivery</h3><p>Delivered AWS migration, EKS/ECS, CI/CD, monitoring, backup, release validation and production handover work.</p></li>
          <li><time>Foundation</time><h3>DevOps and infrastructure foundation</h3><p>Worked across Linux, Jenkins, Terraform, Ansible, monitoring, GitHub, Kubernetes concepts and infrastructure operations.</p></li>
        </ol>
      </div>
    </section>

    <section class="section" id="certifications" aria-labelledby="cert-h">
      <div class="wrap split">
        <div><div class="section-head"><p class="eyebrow">Certifications</p><h2 id="cert-h">2x AWS Certified</h2></div>
          <ul class="plain-list">
            <li>AWS Certified Solutions Architect – Associate <a href="https://www.credly.com/badges/523c4485-e853-457e-bcc3-cdd6bac4a83c/linked_in_profile">Verify credential</a></li>
            <li>AWS Certified CloudOps Engineer – Associate <a href="https://skillsprofile.skillbuilder.aws/user/saurabhdindokar/certification-badges">AWS skills profile</a></li>
          </ul></div>
        <div id="awards"><div class="section-head"><p class="eyebrow">Awards</p><h2>Recognition</h2></div>
          <ul class="plain-list">
            <li>Best Performer <span>Delivery ownership and dependable DevOps execution</span></li>
            <li>Best Mentor <span>Guiding team members and knowledge transfer</span></li>
            <li>Best Team Lead <span>Coordination, accountability and task ownership</span></li>
          </ul></div>
      </div>
    </section>

    <section class="section" id="contact" aria-labelledby="contact-h">
      <div class="wrap">
        <div class="section-head"><p class="eyebrow">Contact</p><h2 id="contact-h">Talk to me about platform engineering</h2></div>
        <ul class="plain-list contact-list">
          <li>Email <a href="mailto:sirdindokar@gmail.com">sirdindokar@gmail.com</a></li>
          <li>LinkedIn <a href="https://www.linkedin.com/in/saurabhdindokar/" rel="me">linkedin.com/in/saurabhdindokar</a></li>
          <li>GitHub <a href="https://github.com/saurabhdindokar" rel="me">github.com/saurabhdindokar</a></li>
          <li>Resume <a href="resume/Saurabh_Dindokar_AWS_DevOps_Resume.pdf">Download PDF</a></li>
          <li>Location <span>Pune, India</span></li>
        </ul>
      </div>
    </section>"""
    schema = {"@context": "https://schema.org", "@type": "Person", "name": "Saurabh Dindokar", "url": SITE,
              "jobTitle": "Platform Engineer", "worksFor": {"@type": "Organization", "name": "KSB Tech"},
              "address": {"@type": "PostalAddress", "addressLocality": "Pune", "addressCountry": "IN"},
              "knowsAbout": ["Platform engineering", "DevOps", "Site reliability engineering", "Kubernetes", "GitOps", "AWS", "Terraform", "GitLab CI/CD"],
              "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": "AWS Certified Solutions Architect – Associate"},
                                {"@type": "EducationalOccupationalCredential", "name": "AWS Certified CloudOps Engineer – Associate"}],
              "sameAs": ["https://github.com/saurabhdindokar", "https://www.linkedin.com/in/saurabhdindokar/"]}
    shell("index.html", "Saurabh Dindokar | Platform Engineer", "Platform Engineer at KSB Tech, Pune. Platform, DevOps, SRE, AIOps and solution architecture: repeatable delivery, tested recovery and clear operations on AWS and Kubernetes.",
          body, schema, hero_js=True)

# ---------------- KSB page ----------------
def ksb_page():
    path, rel = "platform-work/index.html", "../"
    nav = page_nav([(k["id"], k["title"]) for k in KSB])
    secs = ""
    for k in KSB:
        rows = ""
        if k.get("problem"): rows += f"<dt>Problem</dt><dd>{E(k['problem'])}</dd>"
        rows += f"<dt>What I did</dt><dd>{ul(k['did'])}</dd>"
        rows += f"<dt>Result</dt><dd>{E(k['result'])}</dd>"
        if k.get("learned"): rows += f"<dt>What I learned</dt><dd>{E(k['learned'])}</dd>"
        fig = figure(rel, k["diagram"][0], k["diagram"][1], "Generic flow, no internal names") if k.get("diagram") else ""
        secs += (f'<section class="doc-section" id="{k["id"]}" aria-labelledby="{k["id"]}-h"><div class="wrap"><div class="read">'
                 f'<div class="chip-row">{chip(k["status"], STATUS)}</div><h2 id="{k["id"]}-h">{E(k["title"])}</h2>'
                 f'<dl class="kv">{rows}</dl></div>{fig}</div></section>')
    body = f"""
    <section class="page-hero"><div class="wrap">
      {crumbs(rel, [("Home", "index.html"), ("Platform work at KSB Tech", "")])}
      <div class="chip-row">{chip("pro")}</div>
      <h1>Platform work at KSB Tech</h1>
      <p class="lead">Platform Engineer at KSB Tech since August 2026, working on a cloud platform. This page lists my work so far and its status. Internal names, systems, people and figures are left out on purpose.</p>
      <ul class="meta-row"><li><b>Completed</b>3 items</li><li><b>Rollout in progress</b>1 item</li><li><b>In progress</b>5 items</li></ul>
      {nav}
    </div></section>{secs}"""
    shell(path, "Platform work at KSB Tech", "What I have done as a Platform Engineer at KSB Tech since August 2026: tested database restore, a reusable merge request quality gate, central dependency automation and operations readiness, with status.", body)

# ---------------- project pages ----------------
def project_header(rel, p, card, label, parent):
    meta = "".join(f"<li><b>{E(k)}</b>{E(v)}</li>" for k, v in p["meta"] if k not in ("Availability",))
    dl = "".join(f'<a class="btn btn-ghost" href="{E(h)}">{"PDF" if h.endswith(".pdf") else "Word"}</a>' for h in dict.fromkeys(p["downloads"]))
    return (f'{crumbs(rel, [("Home", "index.html"), parent, (card["title"], "")])}<div class="chip-row">{chip(label)}</div>'
            f'<h1>{E(card["title"])}</h1><p class="lead">{E(card["sub"])}. {E(p["description"])}</p><ul class="meta-row">{meta}</ul>'
            f'<div class="downloads">{dl}</div>')

def tags_of(p):
    for s in p["sections"]:
        if s["tags"]:
            return '<ul class="tags" aria-label="Technologies">' + "".join(f"<li>{E(t)}</li>" for t in s["tags"]) + "</ul>"
    return ""


ALT = {
 "independent-01": "VPC across two Availability Zones with public, app and data subnets. An Internet Gateway and optional NAT Gateways handle egress, Systems Manager interface endpoints serve the app tier, both app tiers reach Amazon S3 through the S3 gateway endpoint, and VPC Flow Logs go to CloudWatch Logs.",
 "independent-02": "Users reach an HTTPS Application Load Balancer with an ACM certificate. A target group with health checks sends traffic to EC2 instances in two Availability Zones in an Auto Scaling group, which use a private PostgreSQL RDS database with a managed secret, CloudWatch metrics and Systems Manager instead of SSH.",
 "independent-03": "Users reach an Application Load Balancer and IP target group in front of an ECS service running Fargate tasks in private subnets. Images come from Amazon ECR with scan on push; execution and task roles, CloudWatch Logs, Container Insights and target tracking autoscaling support the service.",
 "independent-04": "Private Amazon EKS cluster: approved private connectivity to a private API endpoint, KMS envelope encryption and control-plane logs in CloudWatch. A managed node group in private subnets runs system and application pods with VPC CNI, CoreDNS and kube-proxy, pulls images from Amazon ECR and is managed with Systems Manager.",
 "independent-05": "An object upload to a versioned, KMS-encrypted S3 bucket triggers an EventBridge rule that sends events to an encrypted SQS queue. A Python Lambda processor reads in batches, logs to CloudWatch Logs and X-Ray, and failed messages go to a dead-letter queue with a CloudWatch alarm and an encrypted SNS topic.",
 "independent-06": "Cross-account audit access: IAM Identity Center or a federated role uses MFA and an external ID to call STS AssumeRole for a time-limited auditor role in the member account, limited by a permissions boundary and ViewOnlyAccess. IAM Access Analyzer findings and CloudTrail with CloudWatch Logs provide governance evidence.",
 "independent-07": "AWS Organization with Control Tower lifecycle: the Organizations root holds Security, Infrastructure, Workloads and Sandbox OUs with an approved-region SCP. IAM Identity Center handles sign-in to member accounts, AWS KMS encrypts the organization CloudTrail, and logs go to a central versioned S3 archive.",
 "project-01": "On-premises to Amazon EKS migration: users reach Route 53 and an Application Load Balancer managed by the AWS Load Balancer Controller. The EKS cluster in private subnets runs Scala, Node.js, Java and Angular pods with liveness and readiness probes. A Git commit goes through Jenkins to Amazon ECR, and Argo CD syncs the cluster.",
 "project-02": "CI/CD release flow: a Git push or release tag starts a Jenkins pipeline that builds and tests, builds and tags a Docker image for Amazon ECR and stores artifacts in S3, with IAM roles granting access. A release approval gates the deployment stage, which deploys to the EKS or ECS runtime and sends logs to CloudWatch, with a rollback runbook.",
 "project-03": "Monitoring and backup: application workloads send logs and metrics to CloudWatch with retention, alarms, notifications, cost review and incident runbooks. Backup and restore covers S3 lifecycle, the Jenkins server with EBS snapshots, Kubernetes persistent volumes, Elasticsearch and MongoDB, with a restore runbook and restore validation.",
 "project-04": "ECS Fargate migration: users reach Route 53, CloudFront and AWS WAF, with static assets in S3. An Application Load Balancer sends traffic to ECS Fargate services in private subnets that use RDS PostgreSQL, DocumentDB and ElastiCache Redis, pull images from Amazon ECR and connect separately to Secrets Manager and CloudWatch.",
 "project-05": "Windows and IIS operations: users reach DNS and IIS on Windows Server running a .NET application and a WordPress site with a database. A CloudWatch agent feeds a CloudWatch dashboard, and DevOps operations use a PowerShell runbook and a backup process to S3 or backup storage.",
 "project-06": "Automation flow: a Git repository triggers Jenkins CI and deployment automation with Helm charts. Terraform provisions and Ansible configures Dev, QA and Stage environments that run Kubernetes workloads and applications, with logs in ELK and Elasticsearch, dashboards and reports, and shell scripts for daily operations.",
 "project-07": "Developers push to GitHub repositories, Jenkins master and agents build Docker images, and the Kubernetes runtime runs application workloads. Prometheus metrics feed Grafana dashboards, application logs are collected, Terraform keeps versioned state in S3, and release support uses Grafana.",
}

GAPS = []

def render_sections(order, path, extra_top=""):
    nav = page_nav([(i, t) for i, t, _, _ in order])
    out = "".join(doc_section(i, t, inner, wide) for i, t, inner, wide in order)
    return nav, out

def professional(p):
    path = p["path"]; rel = rel_of(path); card = C["cards"][path]
    S = {s["id"]: s for s in p["sections"]}
    num = re.match(r"project-pocs/(0\d)", path).group(1)
    dname = [n for n in os.listdir(os.path.join(R, "assets", "diagrams")) if n.startswith(f"project-{num}-") and n.endswith(".svg")][0][:-4]
    ms = sentences(S["monitoring-security"]["html"])
    sec_s = [s for s in ms if re.search(r"secur|IAM|secret|least|private network", s, re.I)]
    rel_s = [s for s in ms if s not in sec_s]
    order = [("problem", "Problem", S["business-problem"]["html"], False),
             ("context", "Context and limits", S["overview"]["html"] + "<h3>My role</h3>" + S["responsibilities"]["html"] + tags_of(p), False),
             ("architecture", "Architecture", figure(rel, dname, ALT[dname[:dname.index('-', dname.index('-') + 1)]])
              + '<div class="read"><h3>What was implemented</h3>' + S["implementation"]["html"] + "<h3>Delivery steps</h3>" + S["deployment-flow"]["html"]
              + ("<h3>Representative snippet</h3><pre><code>" + E(S["code"]["code"].strip()) + "</code></pre>" if S["code"]["code"].strip() else "") + "</div>", True),
             ("decisions", "Decisions and trade-offs", "<h3>Challenges</h3>" + S["challenges"]["html"] + "<h3>Approach</h3>" + S["solution"]["html"], False)]
    if sec_s: order.append(("security", "Security", ul(sec_s), False))
    order.append(("reliability", "Reliability", (ul(rel_s) if rel_s else "") + "<h3>Related incident experience</h3>" + S["incident-experience"]["html"], False))
    order.append(("evidence", "Evidence", "<h3>Validation</h3>" + S["validation"]["html"] + "<h3>Outcome</h3>" + S["outcome"]["html"]
                  + "<h3>Lessons learned</h3>" + S["lessons"]["html"], False))
    GAPS.append((path, ["Cost", "Rollback (only mentioned inside other sections)", "What I would improve", "Pipeline screenshots (old placeholder removed)"]))
    nav, secs = render_sections(order, path)
    body = (f'<section class="page-hero"><div class="wrap">{project_header(rel, p, card, "pro", ("Professional work", "project-pocs/index.html"))}{nav}</div></section>{secs}')
    shell(path, card["title"], p["description"], body)

def independent(p):
    path = p["path"]; rel = rel_of(path); card = C["cards"][path]
    S = {s["id"]: s for s in p["sections"]}
    num = re.match(r"independent-projects/(0\d)", path).group(1)
    dname = [n for n in os.listdir(os.path.join(R, "assets", "diagrams")) if n.startswith(f"independent-{num}-") and n.endswith(".svg")][0][:-4]
    png = f"downloads/architecture/{dname[len('independent-'):]}.png"
    order = [("problem", "Problem", S["problem"]["html"], False),
             ("context", "Context and limits", S["overview"]["html"] + tags_of(p), False),
             ("architecture", "Architecture", figure(rel, dname, ALT[dname[:dname.index('-', dname.index('-') + 1)]])
              + f'<div class="read"><p><a href="{png}">Download the diagram as PNG</a></p><h3>What I built</h3>' + S["implementation"]["html"] + "</div>", True),
             ("decisions", "Decisions and trade-offs", S["decisions"]["html"], False),
             ("security", "Security", S["security"]["html"], False),
             ("reliability", "Reliability", S["reliability"]["html"], False),
             ("cost", "Cost", S["cost"]["html"], False),
             ("evidence", "Evidence", S["validation"]["html"] + "<h3>Delivery and verification runbook</h3>" + S["runbook"]["html"]
              + "<h3>Key learnings</h3>" + S["learnings"]["html"], False)]
    if num in ("01", "02", "05"):
        order[3] = ("decisions", "Decisions and trade-offs", S["decisions"]["html"] + f'<p>Written up as a decision record: <a href="{rel}decisions/index.html">architecture decision records</a>.</p>', False)
    GAPS.append((path, ["Rollback", "What I would improve"]))
    nav, secs = render_sections(order, path)
    body = (f'<section class="page-hero"><div class="wrap">{project_header(rel, p, card, "lab", ("Self-built labs", "independent-projects/index.html"))}{nav}</div></section>{secs}')
    shell(path, card["title"], p["description"], body)

def farmer():
    f = C["farmer"]; path = "personal-projects/farmer-buddy/index.html"; rel = rel_of(path)
    B = {b["title"]: b["html"] for b in f["blocks"]}
    get = lambda prefix: next(v for k, v in B.items() if k.startswith(prefix))
    card = C["cards"][path]
    order = [("problem", "Problem", get("A digital companion"), False),
             ("context", "Context and limits", '<details class="acc"><summary>Features designed around farmer needs</summary><div class="acc-body">'
              + get("Designed around") + '</div></details><details class="acc"><summary>Journeys for each role</summary><div class="acc-body">'
              + get("Clear journeys") + "</div></details>", False),
             ("architecture", "Architecture", '<div class="read">' + get("Simple, server-rendered") + "</div>"
              + figure(rel, "farmer-buddy-architecture", "Farmer Buddy architecture: web interface, ASP.NET Web Forms on IIS Express, C# logic, SQL Server and a weather service")
              + '<div class="read"><h3>Changes I made</h3>' + get("From legacy") + "</div>", True),
             ("improve", "What I would improve", get("What comes next"), False),
             ("evidence", "Evidence", get("Evidence"), False)]
    GAPS.append((path, ["Decisions and trade-offs (only inside 'Changes I made')", "Security (only inside 'Changes I made')", "Reliability", "Cost", "Rollback"]))
    nav, secs = render_sections(order, path)
    body = (f'<section class="page-hero"><div class="wrap">{crumbs(rel, [("Home", "index.html"), ("Farmer Buddy", "")])}'
            f'<div class="chip-row">{chip("lab")}</div><h1>Farmer Buddy: legacy modernisation</h1>'
            f'<p class="lead">{E(f["description"] or card["summary"])}</p>'
            f'<ul class="tags">' + "".join(f"<li>{E(t)}</li>" for t in card["tags"] if t != "Mermaid") + f'</ul>{nav}</div></section>{secs}')
    shell(path, "Farmer Buddy legacy modernisation", f["description"] or card["summary"], body)

# ---------------- listings ----------------
def listing(path, title, lead, entries, label):
    rel = rel_of(path)
    body = (f'<section class="page-hero"><div class="wrap">{crumbs(rel, [("Home", "index.html"), (title, "")])}<div class="chip-row">{chip(label)}</div>'
            f'<h1>{E(title)}</h1><p class="lead">{E(lead)}</p></div></section><section class="section"><div class="wrap">'
            f'<ul class="plist">' + "".join(prow(e, rel) for e in entries) + "</ul></div></section>")
    shell(path, title, lead, body)

def h2doc(path, data, title, lead, label, extra=""):
    rel = rel_of(path)
    blocks = "".join(f'<details class="acc"><summary>{E(b["title"])}</summary><div class="acc-body">{b["html"]}</div></details>' for b in data["blocks"])
    body = (f'<section class="page-hero"><div class="wrap">{crumbs(rel, [("Home", "index.html"), (title, "")])}<div class="chip-row">{chip(label)}</div>'
            f'<h1>{E(title)}</h1><p class="lead">{E(lead)}</p>{extra}</div></section><section class="section"><div class="wrap read">{blocks}</div></section>')
    shell(path, title, lead, body)

def simple(path, title, lead, inner, label=None, schema=None):
    rel = rel_of(path)
    body = (f'<section class="page-hero"><div class="wrap">{crumbs(rel, [("Home", "index.html"), (title, "")])}'
            + (f'<div class="chip-row">{label}</div>' if label else "")
            + f'<h1>{E(title)}</h1><p class="lead">{E(lead)}</p></div></section>{inner}')
    shell(path, title, lead, body, schema)

# ---------------- reference pages ----------------
def sre():
    rel = "../"
    inner = f"""
    <section class="doc-section" id="loop"><div class="wrap"><div class="read"><h2>The reliability loop</h2>
      <p class="note">Reference design, not a description of a live system. Every target on this page is an example, not a measured result.</p></div>
      {figure(rel, "sre-reliability-loop", "SRE loop: SLIs feed SLOs and an error budget, burn-rate alerts open incidents, postmortems feed improvements", "Reference design")}</div></section>
    <section class="doc-section" id="slos"><div class="wrap read"><h2>Example SLIs and SLOs</h2>
      <div class="table-wrap"><table><thead><tr><th>SLI</th><th>How it is measured</th><th>Example SLO</th></tr></thead><tbody>
      <tr><td>Availability</td><td>Successful requests divided by valid requests</td><td>99.5% over 28 days (example)</td></tr>
      <tr><td>Latency</td><td>Share of requests answered faster than 300 ms</td><td>95% over 28 days (example)</td></tr>
      <tr><td>Freshness</td><td>Share of records processed within 10 minutes of arrival</td><td>99% over 28 days (example)</td></tr>
      <tr><td>Recoverability</td><td>Share of scheduled restore tests that pass</td><td>All scheduled tests pass (example)</td></tr>
      </tbody></table></div>
      <p>An SLI is measured from the user's side where possible. An SLO is a target for that SLI. The error budget is what the SLO allows to fail, for example 0.5% of requests over 28 days.</p></div></section>
    <section class="doc-section" id="budget"><div class="wrap read"><h2>Error budget policy</h2>
      <ul><li>Budget left: teams ship features at the normal pace.</li>
      <li>Budget burning fast: the on-call engineer is paged and the team looks at recent changes first.</li>
      <li>Budget spent: reliability work comes before new features until the SLO is met again.</li>
      <li>Repeated misses: the SLO, the architecture or the alerting is reviewed with the service owner.</li>
      <li>Planned maintenance and dependency failures are recorded, not hidden.</li></ul></div></section>
    <section class="doc-section" id="alerts"><div class="wrap read"><h2>Alert design</h2>
      <ul><li>Page a person only for user impact: fast error budget burn. Slow burn opens a ticket.</li>
      <li>Alert on symptoms (errors, latency) before causes (CPU, memory).</li>
      <li>Every alert has an owner, a runbook link and a dashboard link.</li>
      <li>Noisy alerts are reviewed and either fixed, tuned or deleted.</li>
      <li>Related alerts are grouped by service so one problem means one page.</li></ul></div></section>
    <section class="doc-section" id="incidents"><div class="wrap read"><h2>Incident flow</h2>
      <ol><li>Detect: an alert or a user report opens an incident.</li><li>Declare: name an incident lead and a communication owner.</li>
      <li>Mitigate first: roll back, fail over or scale, then investigate.</li><li>Resolve and verify: confirm recovery with the SLI, not only with logs.</li>
      <li>Learn: write a blameless postmortem and track the action items.</li></ol></div></section>
    <section class="doc-section" id="postmortem"><div class="wrap read"><h2>Blameless postmortem template</h2>
<pre><code>Title and date
Summary: what happened and who was affected, in two or three sentences
Impact: which SLOs were affected and how much error budget was used
Timeline: detection, key decisions, mitigation, resolution
Root causes and contributing factors (systems and processes, never people)
What went well
Where we were lucky
Action items: owner, priority, due date, tracking link
Follow-up review date</code></pre></div></section>
    <section class="doc-section" id="related"><div class="wrap read"><h2>Where this connects to my work</h2>
      <ul><li><a href="{rel}platform-work/index.html#restore">Tested database restore at KSB Tech</a> (completed)</li>
      <li><a href="{rel}platform-work/index.html#observability">Observability and a simple health overview</a> (in progress)</li>
      <li><a href="{rel}project-pocs/03-smart-building-monitoring-backup-poc.html">Monitoring, backup and cost optimisation</a> (professional work)</li>
      <li><a href="{rel}project-pocs/07-digital-media-kubernetes-monitoring-poc.html">Kubernetes monitoring and release support</a> (professional work)</li></ul></div></section>"""
    simple("sre/index.html", "SRE practice: SLOs, alerts and incidents", "Example SLIs and SLOs, an error budget policy, alert design, an incident flow and a blameless postmortem template.", inner, chip("ref"))

def aiops():
    rel = "../"
    inner = f"""
    <section class="doc-section" id="flow"><div class="wrap"><div class="read"><h2>From signals to an approved action</h2>
      <p class="note">Reference design and a learning topic. I have not built or run this system. No action happens without human approval.</p></div>
      {figure(rel, "aiops-assisted-operations", "AIOps flow: metrics, logs and events are collected, anomalies detected and alerts grouped, an AI summary suggests a runbook, a human approves the action, and every step is logged", "Reference design")}</div></section>
    <section class="doc-section" id="stages"><div class="wrap read"><h2>Stages</h2>
      <div class="table-wrap"><table><thead><tr><th>Stage</th><th>What happens</th><th>Guardrail</th></tr></thead><tbody>
      <tr><td>Collect</td><td>Metrics, logs, events and deployment changes in one place, with shared labels such as service and environment</td><td>Only the data the use case needs</td></tr>
      <tr><td>Detect</td><td>Anomaly detection on key metrics compares now with normal behaviour</td><td>Start with a few signals; review false alarms</td></tr>
      <tr><td>Group</td><td>Alerts for the same service and time window become one incident</td><td>Grouping rules are readable and versioned</td></tr>
      <tr><td>Summarise</td><td>An AI summary explains what changed and suggests a runbook from a curated library</td><td>Suggestions link to their sources</td></tr>
      <tr><td>Approve</td><td>A person reads the summary and approves, edits or rejects the step</td><td>No automatic action in production</td></tr>
      <tr><td>Act and record</td><td>The approved runbook step runs; the result and the decision are logged</td><td>Audit log for every step</td></tr>
      </tbody></table></div></div></section>
    <section class="doc-section" id="risks"><div class="wrap read"><h2>Risks and controls</h2>
      <dl class="kv"><dt>Wrong suggestions</dt><dd>A human approves every action; suggestions show their sources; rejected suggestions are reviewed.</dd>
      <dt>Data privacy</dt><dd>Mask personal and secret data before it reaches a model; keep data in approved regions and services.</dd>
      <dt>Access limits</dt><dd>The assistant reads with least privilege and cannot change production by itself.</dd>
      <dt>Audit log</dt><dd>Every summary, suggestion, approval and action is recorded with who and when.</dd></dl></div></section>
    <section class="doc-section" id="learning"><div class="wrap read"><h2>What I am learning now</h2>
      <ul><li>How anomaly detection on metrics works and where it gives false alarms.</li>
      <li>How to group alerts by service and time window.</li>
      <li>How to write runbooks that a person and an assistant can both follow.</li></ul>
      <p>Related: <a href="{rel}sre/index.html">SRE practice</a> and <a href="{rel}platform-work/index.html#observability">observability work at KSB Tech</a> (in progress).</p></div></section>"""
    simple("aiops/index.html", "AI-assisted operations (AIOps)", "Metrics, logs and events to anomaly detection, alert grouping and an AI summary with a suggested runbook, with human approval and an audit log.", inner, chip("ref") + chip("learn"))

def golden():
    rel = "../"
    steps = [("Git and merge request", "Every change starts as a merge request.", None),
             ("Reusable CI components", "Teams include shared, tested pipeline parts instead of copying YAML.", None),
             ("Quality gate", "One linter per language; judges only new code; starts as advice.", ("platform-work/index.html#quality-gate", "Built at KSB Tech (completed)")),
             ("Central dependency updates", "A nightly service opens update merge requests that pass the same checks.", ("platform-work/index.html#dependency-automation", "Built at KSB Tech (rollout in progress)")),
             ("GitOps delivery", "Argo CD syncs what is in Git; rollback means reverting a commit.", ("platform-work/index.html#gitops", "Supporting at KSB Tech (in progress)")),
             ("Health probes", "Liveness and readiness probes let Kubernetes restart and route safely.", ("platform-work/index.html#k8s-health", "Supporting at KSB Tech (in progress)")),
             ("Tested backups", "Restores are practised and documented, not assumed.", ("platform-work/index.html#restore", "Done at KSB Tech (completed)")),
             ("Observability", "Metrics, logs and alerts with a simple health overview per service.", ("platform-work/index.html#observability", "Designing at KSB Tech (in progress)"))]
    rows = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{f'<a href=\"{rel}{c[0]}\">{E(c[1])}</a>' if c else 'Reference design'}</td></tr>" for a, b, c in steps)
    inner = f"""
    <section class="doc-section" id="path"><div class="wrap"><div class="read"><h2>Git to production on one paved path</h2>
      <p class="note">Reference design. It combines parts I have built or supported with parts that are design only; the table shows which is which.</p></div>
      {figure(rel, "platform-golden-path", "Golden path: commit, merge request, reusable CI, quality gate, versioned image, GitOps sync to Kubernetes, with probes, tested backups and observability", "Reference design")}</div></section>
    <section class="doc-section" id="steps"><div class="wrap read"><h2>Steps and where I have done them</h2>
      <div class="table-wrap"><table><thead><tr><th>Step</th><th>What it gives teams</th><th>My evidence</th></tr></thead><tbody>{rows}</tbody></table></div></div></section>
    <section class="doc-section" id="principles"><div class="wrap read"><h2>Principles</h2>
      <ul><li>The paved path is the easy path, not the only path.</li><li>Safe defaults: checks start as advice, then become rules when teams are ready.</li>
      <li>Everything is in Git, so every change can be reviewed and reverted.</li><li>Recovery is tested before it is needed.</li></ul></div></section>"""
    simple("golden-path/index.html", "Platform golden path", "A reference design for going from Git to production with reusable CI, a quality gate, GitOps, health probes, tested backups and observability.", inner, chip("ref"))

def decisions():
    rel = "../"
    adrs = [
        ("adr-001", "ADR-001: Administer instances with Systems Manager, not SSH",
         "Private instances in the VPC and three-tier labs still need administration.",
         "Instances use Systems Manager instead of SSH ingress. Systems Manager endpoints support administration without opening SSH ingress.",
         ["No inbound SSH port in the security groups.", "Private subnets need Systems Manager interface endpoints or another approved path.", "Interface endpoints can add hourly and data-processing charges."],
         [("independent-projects/01-secure-multi-az-vpc.html", "Secure Multi-AZ VPC Foundation"), ("independent-projects/02-three-tier-aws-platform.html", "Three-Tier AWS Platform")]),
        ("adr-002", "ADR-002: NAT Gateway mode defaults to none",
         "Validating the network module should not create accidental hourly and data-processing charges.",
         "NAT mode defaults to none. Production can use one NAT Gateway per Availability Zone to remove a single-AZ egress dependency.",
         ["The development example has no NAT Gateway, so private subnets have no outbound internet by default.", "Higher availability in production is an explicit, visible choice with a known cost.", "Data subnets receive no default internet route in any mode."],
         [("independent-projects/01-secure-multi-az-vpc.html", "Secure Multi-AZ VPC Foundation")]),
        ("adr-003", "ADR-003: Buffer events with SQS and keep failures in a dead-letter queue",
         "Events can arrive faster than they can be processed, and failed messages must not disappear.",
         "SQS decouples event arrival rate from processing capacity. Reserved concurrency protects downstream systems. The DLQ retains failed messages for investigation rather than silently discarding them.",
         ["Production business logic must be idempotent.", "A dead-letter queue needs an alarm and an owner.", "The handler logs metadata only."],
         [("independent-projects/05-serverless-event-platform.html", "Reliable Serverless Event Platform")]),
    ]
    inner = ""
    for aid, title, ctx, dec, cons, src in adrs:
        inner += (f'<section class="doc-section" id="{aid}"><div class="wrap read"><h2>{E(title)}</h2><dl class="kv"><dt>Status</dt><dd>Accepted (self-built lab)</dd>'
                  f"<dt>Context</dt><dd>{E(ctx)}</dd><dt>Decision</dt><dd>{E(dec)}</dd><dt>Consequences</dt><dd>{ul(cons)}</dd>"
                  f"<dt>Source</dt><dd>" + ", ".join(f'<a href="{rel}{h}">{E(t)}</a>' for h, t in src) + "</dd></dl></div></section>")
    simple("decisions/index.html", "Architecture decision records", "Three short decision records, taken only from decisions already described on my lab pages.", inner, chip("lab"))

# ---------------- other pages ----------------
def others():
    pro = [e for e in ENTRIES if e["href"].startswith("project-pocs/")]
    lab = [e for e in ENTRIES if e["href"].startswith("independent-projects/")]
    listing("project-pocs/index.html", "Professional work", "Public-safe case studies of migration, delivery, operations and reliability work. Client names, internal repositories and confidential details are left out.", pro, "pro")
    listing("independent-projects/index.html", "Self-built labs", "Infrastructure as Code labs built on my own for hands-on practice. Terraform format, init and validate passed; no live AWS deployment is claimed.", lab, "lab")
    listing("case-studies/index.html", "Case study library", "The professional case studies in one list. Each page has the problem, context, architecture, decisions and evidence.", pro, "pro")
    h2doc("pocs/index.html", C["pocs"], "POC blueprints", "Planned proof-of-concept labs that can be built with dummy applications and data. These are plans, not finished work.", "ref")
    pres = C["presentation"]
    h2doc("presentations/aws-devops-portfolio-presentation.html", pres, "Portfolio presentation", "A short summary of selected work. The slide deck is available as a PowerPoint download.", "pro",
          '<div class="downloads"><a class="btn btn-ghost" href="Saurabh_Dindokar_AWS_DevOps_Portfolio_Presentation.pptx">Download the slides (PowerPoint)</a></div>')
    about = """<section class="section"><div class="wrap read">
      <h2>What is here</h2><ul><li>Home page with my KSB Tech work, five views, projects and contact</li><li>Professional case studies and self-built labs</li>
      <li>Reference designs: golden path, SRE practice, AI-assisted operations, decision records</li><li>draw.io architecture diagrams (SVG plus editable .drawio files)</li></ul>
      <h2>How it is built</h2><p>Plain HTML and CSS generated by a small Python script, a self-hosted Three.js hero, self-hosted Inter and Manrope fonts, and no third-party scripts or trackers. A strict Content-Security-Policy is set in every page.</p>
      <h2>Public-safe by design</h2><p>No client names, internal project names, private repositories, credentials, private URLs, account IDs or organisation-owned source code are included.</p>
      <h2>Licences</h2><ul><li>Three.js: MIT (assets/vendor/three/LICENSE)</li><li>Inter and Manrope: SIL Open Font License 1.1 (assets/fonts)</li><li>Brand logos: Simple Icons (CC0); AWS and Kubernetes icons from the draw.io stencil libraries</li></ul>
    </div></section>"""
    simple("site-readme.html", "About this site", "How this portfolio is built and what it contains.", about)
    simple("project-pocs/README.html", "About the professional case studies", "Seven public-safe case studies of professional work.",
           '<section class="section"><div class="wrap read"><p>Each case study keeps client names, internal project names and confidential implementation details out. Every page links to a PDF and a Word version.</p><p><a class="btn btn-ghost" href="index.html">See all professional work</a></p></div></section>', chip("pro"))

def sitemap():
    urls = "".join(f"  <url><loc>{url_of(p)}</loc><lastmod>{TODAY}</lastmod></url>\n" for p in sorted(set(PAGES)))
    open(os.path.join(R, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')

if __name__ == "__main__":
    home(); ksb_page()
    for p in C["professional"]: professional(p)
    for p in C["independent"]: independent(p)
    farmer(); sre(); aiops(); golden(); decisions(); others(); sitemap()
    json.dump(GAPS, open(os.path.join(HERE, "content-gaps.json"), "w", encoding="utf-8"), indent=1)
    print(len(PAGES), "pages written")
