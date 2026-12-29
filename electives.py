"""Electives (MCA, BCA) and specialization courses (MBA, BBA), taken from the original programme pages."""
from html import escape as e

SPEC_COURSES = {
  "Finance": [("Financial Decision Making", "Sem 3"), ("Behavioural Finance & Digital Financial Services", "Sem 3"), ("Investment Analysis & Portfolio Management", "Sem 3"), ("Derivative Markets & Risk Management", "Sem 4"), ("Global Financial Management", "Sem 4"), ("Corporate Taxation & International Tax Systems", "Sem 4")],
  "International Business": [("International Business Environment", "Sem 3"), ("Export-Import Management", "Sem 3"), ("Global Business Challenges & Emerging Trends", "Sem 3"), ("Global Marketing Management", "Sem 4"), ("International Trade Policy & Practices", "Sem 4"), ("International Business Law & Commercial Arbitration", "Sem 4")],
  "Marketing": [("Retail Management", "Sem 3"), ("Strategic Sales & Customer Relationship Management", "Sem 3"), ("Consumer Behaviour", "Sem 3"), ("Strategic Brand Management", "Sem 4"), ("Customer Services Management", "Sem 4"), ("Marketing Intelligence & Analytics", "Sem 4")],
  "Human Resource": [("Employment Laws & Industrial Relations", "Sem 3"), ("Strategic Talent Management", "Sem 3"), ("Global Human Resource Management", "Sem 3"), ("Agile People Management & Leadership", "Sem 4"), ("Emotional Intelligence & Employee Wellbeing", "Sem 4"), ("People Analytics & HR Metrics", "Sem 4")],
  "Operations": [("Production & Operations Management", "Sem 3"), ("Operations Strategy & Planning", "Sem 3"), ("Project Planning & Execution", "Sem 3"), ("Operations Research for Business Decisions", "Sem 4"), ("Quality Management & Business Excellence", "Sem 4"), ("Supply Chain Strategy & Logistics", "Sem 4")],
  "Business Analytics": [("Business Analytics", "Sem 3"), ("Business Data Visualization", "Sem 3"), ("Python Programming for Business Analytics", "Sem 3"), ("Database Management using SQL", "Sem 4"), ("Machine Learning and Artificial Intelligence", "Sem 4"), ("Predictive Analytics & Data Mining", "Sem 4")],
  "Banking": [("Management of Banks and Financial Institutions", "Sem 3"), ("Corporate Banking", "Sem 4"), ("Investment Banking", "Sem 5"), ("Banking Technology and Operations", "Sem 5"), ("Banking Regulation and Risk Management", "Sem 6"), ("International Banking Operations", "Sem 6")],
  "BBA Finance": [("Financial Market and Services", "Sem 3"), ("Personal and Behavioural Finance", "Sem 4"), ("Security Analysis and Portfolio Management", "Sem 5"), ("International Finance Management", "Sem 5"), ("Financial Derivatives", "Sem 6"), ("Project Finance", "Sem 6")],
}

MBA_SPEC_PAIRS = {  # slug -> the two specialization tracks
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
                      f'<h3><i></i>{e(t)} <small>(choose one)</small></h3>'
                      f'<table class="ctable el-t"><thead><tr><th scope="col">Sl. No</th><th scope="col">Course Title</th></tr></thead><tbody>{rows}</tbody></table></div></div>')
        if key in BRIDGE:
            bridge = '<div class="bridge rv"><b>Bridge courses</b>' + "".join(f"<span>{e(c)}</span>" for c in BRIDGE[key]) + "</div>"
        kicker, h = "Electives", 'Explore your <em>elective courses</em>'
        intro = "One course is chosen from each elective group."
    else:
        if key == "mba":
            tabs = [(slug, name, MBA_SPEC_PAIRS[slug]) for slug, name, _ in mba_specs]
            h = 'Select your MBA <em>dual specialization</em>'
        elif key == "bba":
            tabs = [("banking-finance", "Finance and Banking", ("Banking", "BBA Finance"))]
            h = 'BBA specialization <em>in Finance and Banking</em>'
        else:
            # Previously this branch fell through to the BBA specialization, so a
            # new programme would have published BBA's facts under its own name.
            # Fail the build instead: wrong facts are worse than no page.
            raise ValueError(
                f"electives_section: no specialization data for programme {key!r}. "
                "Add its specializations here before generating its page -- "
                "falling back to another programme's data would publish wrong facts."
            )
        btns = "".join(f'<button type="button" class="{"on" if i == 0 else ""}" role="tab" id="tab-{slug}" aria-controls="pane-{slug}" aria-selected="{"true" if i == 0 else "false"}" data-t="{slug}">{e(n)}</button>' for i, (slug, n, _) in enumerate(tabs))
        # A lone pane has no tab to be labelled by, so it is not a tabpanel.
        pane_role = lambda slug: f' role="tabpanel" id="pane-{slug}" aria-labelledby="tab-{slug}"' if len(tabs) > 1 else ""
        panes = "".join(f'<div class="el-pane{" on" if i == 0 else ""}"{pane_role(slug)} data-t="{slug}"><div class="el-two">{spec_table(a, SPEC_COURSES[a])}{spec_table(b, SPEC_COURSES[b])}</div></div>'
                        for i, (slug, n, (a, b)) in enumerate(tabs))
        kicker = "Specialization"
        intro = "The programme includes six courses in each field of specialization."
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
