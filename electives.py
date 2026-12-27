"""Electives (MCA, BCA) and specialisation courses (MBA, BBA), taken from the original programme pages."""
from html import escape as e

SPEC_COURSES = {
  "Finance": [("Financial Decision Making", "Sem III"), ("Behavioural Finance & Digital Financial Services", "Sem III"), ("Investment Analysis & Portfolio Management", "Sem III"), ("Derivative Markets & Risk Management", "Sem IV"), ("Global Financial Management", "Sem IV"), ("Corporate Taxation & International Tax Systems", "Sem IV")],
  "International Business": [("International Business Environment", "Sem III"), ("Export-Import Management", "Sem III"), ("Global Business Challenges & Emerging Trends", "Sem III"), ("Global Marketing Management", "Sem IV"), ("International Trade Policy & Practices", "Sem IV"), ("International Business Law & Commercial Arbitration", "Sem IV")],
  "Marketing": [("Retail Management", "Sem III"), ("Strategic Sales & Customer Relationship Management", "Sem III"), ("Consumer Behaviour", "Sem III"), ("Strategic Brand Management", "Sem IV"), ("Customer Services Management", "Sem IV"), ("Marketing Intelligence & Analytics", "Sem IV")],
  "Human Resource": [("Employment Laws & Industrial Relations", "Sem III"), ("Strategic Talent Management", "Sem III"), ("Global Human Resource Management", "Sem III"), ("Agile People Management & Leadership", "Sem IV"), ("Emotional Intelligence & Employee Wellbeing", "Sem IV"), ("People Analytics & HR Metrics", "Sem IV")],
  "Operations": [("Production & Operations Management", "Sem III"), ("Operations Strategy & Planning", "Sem III"), ("Project Planning & Execution", "Sem III"), ("Operations Research for Business Decisions", "Sem IV"), ("Quality Management & Business Excellence", "Sem IV"), ("Supply Chain Strategy & Logistics", "Sem IV")],
  "Business Analytics": [("Business Analytics", "Sem III"), ("Business Data Visualization", "Sem III"), ("Python Programming for Business Analytics", "Sem III"), ("Database Management using SQL", "Sem IV"), ("Machine Learning and Artificial Intelligence", "Sem IV"), ("Predictive Analytics & Data Mining", "Sem IV")],
  "Banking": [("Management of Banks and Financial Institutions", "Sem III"), ("Corporate Banking", "Sem IV"), ("Investment Banking", "Sem V"), ("Banking Technology and Operations", "Sem V"), ("Banking Regulation and Risk Management", "Sem VI"), ("International Banking Operations", "Sem VI")],
  "BBA Finance": [("Financial Market and Services", "Sem III"), ("Personal and Behavioural Finance", "Sem IV"), ("Security Analysis and Portfolio Management", "Sem V"), ("International Finance Management", "Sem V"), ("Financial Derivatives", "Sem VI"), ("Project Finance", "Sem VI")],
}

MBA_SPEC_PAIRS = {  # slug -> the two specialisation tracks
  "finance-business-analytics": ("Finance", "Business Analytics"),
  "finance-human-resource": ("Finance", "Human Resource"),
  "finance-international-business": ("Finance", "International Business"),
  "finance-marketing": ("Finance", "Marketing"),
  "finance-operations-management": ("Finance", "Operations"),
  "hr-marketing": ("Human Resource", "Marketing"),
}

ELECTIVES = {
  "mca": [("Elective Course–1", ["Advanced Software Engineering Principles", "Advanced Database Management Systems", "Advanced Computer Networks", "UI / UX"]),
          ("Elective Course–2", ["Cloud AI", "Business Intelligence", "Cyber Security Analytics"]),
          ("Elective Course–3", ["Agile Project Management and Testing", "Human Computer Interaction", "Natural Language Processing"])],
  "bca": [("Elective Course–1", ["Fundamentals of Artificial Intelligence", "Cyber Security Essentials", "User Interface Design"]),
          ("Elective Course–2", ["Data Mining", "Ethical Hacking", "UI/UX"]),
          ("Elective Course–3", ["Bigdata Analytics", "Cloud Security", "DevOps"]),
          ("Elective Course–4", ["Deep Learning", "Cyber Law and Digital Forensics", "Software Testing and Quality Assurance"]),
          ("Elective Course–5", ["Recommender Systems", "Web and Application Security", "Software Project Management"])],
}

BRIDGE = {"mca": ["Data Structures using C", "Basic Mathematics"]}


def spec_table(title, rows):
    body = "".join(f"<tr><td>{i+1}</td><td>{e(c)}</td><td>{sem}</td></tr>" for i, (c, sem) in enumerate(rows))
    return (f'<div class="el-card"><h3><i></i>{e(title.replace("BBA ", ""))}</h3>'
            f'<table class="ctable el-t"><thead><tr><th scope="col">Sl. No</th><th scope="col">Course Title</th><th scope="col">Semester</th></tr></thead><tbody>{body}</tbody></table></div>')


def electives_section(key, mba_specs):
    bridge = ""
    if key in ELECTIVES:
        tabs = ELECTIVES[key]
        btns = "".join(f'<button type="button" class="{"on" if i == 0 else ""}" role="tab" id="tab-t{i}" aria-controls="pane-t{i}" aria-selected="{"true" if i == 0 else "false"}" data-t="t{i}">{e(t)}</button>' for i, (t, _) in enumerate(tabs))
        panes = ""
        for i, (t, cs) in enumerate(tabs):
            rows = "".join(f"<tr><td>{j+1}</td><td>{e(c)}</td></tr>" for j, c in enumerate(cs))
            panes += (f'<div class="el-pane{" on" if i == 0 else ""}" role="tabpanel" id="pane-t{i}" aria-labelledby="tab-t{i}" data-t="t{i}"><div class="el-card">'
                      f'<h3><i></i>{e(t)} <small>(Choose only one elective course)</small></h3>'
                      f'<table class="ctable el-t"><thead><tr><th scope="col">Sl. No</th><th scope="col">Course Title</th></tr></thead><tbody>{rows}</tbody></table></div></div>')
        if key in BRIDGE:
            bridge = '<div class="bridge rv"><b>Bridge Courses</b>' + "".join(f"<span>{e(c)}</span>" for c in BRIDGE[key]) + "</div>"
        kicker, h = "Electives", 'Explore Your <em>Elective Pathways</em>'
        intro = "Choose any one from focused electives designed to build advanced skills and align with your career goals."
    else:
        if key == "mba":
            tabs = [(slug, name, MBA_SPEC_PAIRS[slug]) for slug, name, _, _ in mba_specs]
            h = 'Choose Your <em>MBA Specialization</em>'
        elif key == "bba":
            tabs = [("banking-finance", "Banking & Finance", ("Banking", "BBA Finance"))]
            h = 'Choose Your <em>BBA Specialization</em>'
        else:
            # Previously this branch fell through to the BBA specialisation, so a
            # new programme would have published BBA's facts under its own name.
            # Fail the build instead: wrong facts are worse than no page.
            raise ValueError(
                f"electives_section: no specialisation data for programme {key!r}. "
                "Add its specialisations here before generating its page -- "
                "falling back to another programme's data would publish wrong facts."
            )
        btns = "".join(f'<button type="button" class="{"on" if i == 0 else ""}" role="tab" id="tab-{slug}" aria-controls="pane-{slug}" aria-selected="{"true" if i == 0 else "false"}" data-t="{slug}">{e(n)}</button>' for i, (slug, n, _) in enumerate(tabs))
        # A lone pane has no tab to be labelled by, so it is not a tabpanel.
        pane_role = lambda slug: f' role="tabpanel" id="pane-{slug}" aria-labelledby="tab-{slug}"' if len(tabs) > 1 else ""
        panes = "".join(f'<div class="el-pane{" on" if i == 0 else ""}"{pane_role(slug)} data-t="{slug}"><div class="el-two">{spec_table(a, SPEC_COURSES[a])}{spec_table(b, SPEC_COURSES[b])}</div></div>'
                        for i, (slug, n, (a, b)) in enumerate(tabs))
        kicker = "Specialization"
        intro = "Build focused expertise through a dual specialization aligned with your career goals."
    # One tab has nothing to switch to, so BBA shows its courses without a button.
    tab_label = "Elective courses" if key in ELECTIVES else "Specializations"
    tab_row = f'<div class="el-tabs rv" role="tablist" aria-label="{tab_label}">{btns}</div>' if len(tabs) > 1 else ""
    return f'''
<section class="journey electives" id="electives">
  <div class="container">
    <div class="rv"><p class="kicker">{kicker}</p><h2>{h}</h2><p class="lead" style="margin-top:12px">{intro}</p></div>
    {bridge}
    {tab_row}
    <div class="el-body rv">{panes}</div>
  </div>
</section>'''
