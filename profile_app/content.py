"""All profile text lives here, in English and German.

This file is public. Keep out phone numbers, street addresses, client names and referees.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    role: str
    employer: str
    period: str
    points: tuple[str, ...]


@dataclass(frozen=True)
class Project:
    name: str
    period: str
    summary: str
    points: tuple[str, ...]
    tags: tuple[str, ...]
    url: str | None = None  # Add a link once the repository is public.


@dataclass(frozen=True)
class Profile:
    pitch: str
    bio: tuple[str, ...]  # The first two paragraphs are shown bright.
    facts: tuple[tuple[str, str], ...]
    jobs: tuple[Job, ...]
    projects: tuple[Project, ...]
    skills: tuple[tuple[str, str], ...]
    education: tuple[Job, ...]
    certifications: tuple[str, ...]
    languages: tuple[str, ...]
    contact: str
    ui: dict[str, str]


NAME = "Gagan Gowda"
EMAIL = "gowda.gagan14@gmail.com"
SITE = "https://omegaphyx.github.io/"
LINKS = (
    ("email", "Email", f"mailto:{EMAIL}", EMAIL),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/omegaphyx", "linkedin.com/in/omegaphyx"),
    ("github", "GitHub", "https://github.com/OmegaPhyx", "github.com/OmegaPhyx"),
)

BANNER = r"""
   ____ _____ _____ _____ _____
  / __ `/ __ `/ __ `/ __ `/ __ \
 / /_/ / /_/ / /_/ / /_/ / / / /
 \__, /\__,_/\__, /\__,_/_/ /_/
/____/      /____/
""".strip("\n")

PAGES = ("experience", "projects", "skills", "education", "contact")

TAGS_COPILOT = ("Python", "FastAPI", "PostgreSQL", "Redis", "CrewAI", "MCP", "Docker Compose", "LaTeX")
TAGS_AMAES = ("Python", "FastAPI", "CrewAI", "MCP", "Gemini", "PostgreSQL", "Redis", "Kubernetes", "React")
TAGS_FRAUD = ("Python", "scikit-learn", "PyTorch", "TensorFlow", "Vertex AI", "GCP")
TAGS_MARKET = ("Python", "FastAPI", "MongoDB", "Neo4j", "Redis", "Qdrant", "WebSocket", "Docker Compose")
TAGS_FIRE = ("Python", "FastAPI", "PostgreSQL", "Redis", "Celery", "DBSCAN", "Prometheus", "Grafana")

ENGLISH = Profile(
    pitch=(
        "I'm Gagan Gowda, a recent computer science graduate in Heidelberg with two "
        "years of industry experience. See the work behind my CV."
    ),
    bio=(
        "I'm a recent computer science graduate in Heidelberg, looking for a team where "
        "I can build something meaningful.",
        "I like to understand how things work, then make them work better. I've done "
        "that with a bank's data systems, in university research and in software I built "
        "from scratch.",
        "For my master's thesis, I created an AI tutor that finds the gaps in what you "
        "know and writes a course to fill them. Before my master's, I spent two years in "
        "industry, leading a team of five in the second.",
        "My CV has the dates and job titles; this is the work behind them. I can start "
        "immediately and have full work authorisation in Germany.",
    ),
    facts=(
        ("Based in", "Heidelberg, Germany"),
        ("Focus", "Software, data, cloud and AI"),
        ("Available", "Immediately"),
        ("Permit", "Full work authorisation in Germany"),
    ),
    jobs=(
        Job(
            "Research Assistant",
            "Heidelberg University, Physikalisches Institut",
            "Jul 2025 – Sep 2025",
            (
                "I traced a clustering score three times higher than every other method "
                "to an indexing bug, before it reached the group's analysis.",
                "I moved the pipeline from hard clustering to Gaussian Mixture Models, "
                "so each of 84,004 survey records carries an uncertainty score.",
                "I compared methods on how repeatable they were, not only on how well "
                "they scored.",
                "I made the pipeline run 1.75 times faster by resampling at half the "
                "full size.",
            ),
        ),
        Job(
            "Data Engineer",
            "Ahana Systems and Solutions, Bangalore",
            "Mar 2022 – Mar 2024",
            (
                "I built and ran SAP Data Services pipelines for three enterprise "
                "clients, including a bank's month-end, quarter-end and year-end closes.",
                "In my second year, I led the five-person SAP Data Services team and was "
                "the last technical escalation point.",
                "I cut report generation time by 60% across 10 dashboards by tuning SQL "
                "on Sybase IQ, Oracle and SAP HANA.",
                "I took over an undocumented SAP landscape, restored its failing jobs "
                "and handed it over with documentation.",
                "I kept five production servers at 99.9% uptime.",
                "I received the company-wide Shining Star Award in February 2023.",
            ),
        ),
        Job(
            "Data Engineering Intern",
            "Ahana Systems and Solutions, Bangalore",
            "Jan 2022 – Mar 2022",
            (
                "I trained on SQL, SAP Data Services and SAP BusinessObjects "
                "administration.",
            ),
        ),
    ),
    projects=(
        Project(
            "Career Copilot",
            "Aug 2026 – present",
            "I'm building a local platform that collects job postings, tracks my "
            "applications and typesets my CVs.",
            (
                "I split it into eight services, including an orchestrator, an MCP "
                "server, PostgreSQL and Redis.",
                "I added a skill allowlist, so generated documents only use what is in "
                "one verified profile.",
                "I compile the PDFs with LaTeX from several templates.",
            ),
            TAGS_COPILOT,
        ),
        Project(
            "AMAES (master's thesis)",
            "Jan 2026 – Mar 2026",
            "I built a tutoring system that tests what a learner knows and creates a "
            "course for the gaps.",
            (
                "I designed nine AI agents in eight crews to cover assessment, "
                "curriculum design, writing and quality review.",
                "I gave three services their own PostgreSQL databases and linked them "
                "with Redis events.",
                "I deployed it to Google Kubernetes Engine through GitHub Actions.",
                "My thesis grade was 1.3 (German scale, 1.0 is best).",
            ),
            TAGS_AMAES,
        ),
        Project(
            "Fraud Detection vs. AutoML",
            "May 2025",
            "I built a custom fraud model and compared it with Google Cloud AutoML on "
            "the same data.",
            (
                "I worked with 1,272,524 transactions and only 1,643 fraud cases, so I "
                "didn't rely on accuracy.",
                "My stacked random forest and neural network reached a ROC-AUC of 0.974.",
                "At the threshold I chose, it reached 0.81 precision and 0.28 recall on "
                "fraud.",
            ),
            TAGS_FRAUD,
        ),
        Project(
            "Market Dashboard",
            "Jun 2025 – Aug 2025",
            "I built a financial analytics platform with live prices and a chatbot over "
            "market data.",
            (
                "I built nine services, using MongoDB for documents, Neo4j for "
                "relationships and Redis for live state.",
                "I stored stock relationships as a graph, so they can be followed as "
                "edges.",
                "I stream prices over WebSocket, and a separate service scores them for "
                "anomalies.",
            ),
            TAGS_MARKET,
        ),
        Project(
            "Wildfire Alerts",
            "Apr 2025 – Jun 2025",
            "I built a system that turns NASA satellite hotspots into distinct fires and "
            "sends email alerts.",
            (
                "I cluster detections within 10 km, so one fire is reported once.",
                "I split the work across eight services that communicate through Redis.",
                "I set up Prometheus and Grafana to show when data stops arriving.",
            ),
            TAGS_FIRE,
        ),
    ),
    skills=(
        ("SAP", "Data Services (BODS), BusinessObjects BI, S/4HANA (SLT), HANA"),
        ("Databases", "SQL, Oracle 19c, Sybase IQ, PostgreSQL, Redis"),
        ("Data", "ETL pipelines, source-to-target mapping, lineage, data quality checks"),
        ("Programming", "Python, Bash, FastAPI, REST APIs"),
        ("Cloud", "AWS, GCP, Docker, Kubernetes, GitHub Actions, CI/CD"),
        ("Operations", "Red Hat Linux, ServiceNow, incident management, Prometheus, Grafana"),
        ("AI", "pandas, NumPy, scikit-learn, PyTorch, CrewAI, MCP"),
    ),
    education=(
        Job(
            "M.Sc. Applied Computer Science",
            "SRH University Heidelberg",
            "Apr 2024 – Mar 2026",
            (
                "I graduated with an average grade of 1.8 and a thesis grade of 1.3 "
                "(German scale, 1.0 is best).",
            ),
        ),
        Job(
            "B.E. Mechanical Engineering",
            "Visvesvaraya Technological University, Bengaluru",
            "Aug 2015 – Aug 2020",
            (),
        ),
    ),
    certifications=(
        "AWS Certified Data Engineer – Associate (Feb 2024)",
        "AWS Certified Solutions Architect – Associate (Aug 2023)",
    ),
    languages=("English: C1", "German: A2", "Kannada: native"),
    contact="Email is the quickest way to reach me.",
    ui={
        "experience": "Experience",
        "projects": "Projects",
        "skills": "Skills",
        "education": "Education",
        "contact": "Contact",
        "certifications": "Certifications",
        "languages": "Languages",
        "open": "Open project",
        "language": "Deutsch",
        "back": "back",
        "select": "select",
        "enter": "open",
        "quit": "quit",
        "launch": "Open interactive version",
        "launch_note": "Explore my profile in a terminal. Best viewed on a computer; loading takes "
        "several seconds.",
        "skip": "Skip to content",
    },
)

GERMAN = Profile(
    pitch=(
        "Ich bin Gagan Gowda, Informatik-Absolvent in Heidelberg mit zwei Jahren "
        "Berufserfahrung. Hier zeige ich die Arbeit hinter meinem Lebenslauf."
    ),
    bio=(
        "Ich habe 2026 meinen Master in Informatik abgeschlossen und suche ein Team, in "
        "dem ich etwas Sinnvolles aufbauen kann.",
        "Ich möchte verstehen, wie etwas funktioniert, und es dann besser machen. Das "
        "habe ich mit den Datensystemen einer Bank getan, in der Forschung an der "
        "Universität und mit eigener Software.",
        "In meiner Masterarbeit habe ich einen KI-Tutor entwickelt, der Wissenslücken "
        "findet und passende Kurse dazu schreibt. Vor dem Master habe ich zwei Jahre in "
        "der Industrie gearbeitet und im zweiten Jahr ein fünfköpfiges Team geleitet.",
        "Mein Lebenslauf nennt die Stationen, hier zeige ich die Arbeit dahinter. Ich "
        "kann sofort anfangen und habe eine uneingeschränkte Arbeitserlaubnis.",
    ),
    facts=(
        ("Wohnort", "Heidelberg"),
        ("Fokus", "Software, Daten, Cloud und KI"),
        ("Verfügbar", "Ab sofort"),
        ("Erlaubnis", "Uneingeschränkte Arbeitserlaubnis"),
    ),
    jobs=(
        Job(
            "Wissenschaftlicher Mitarbeiter",
            "Universität Heidelberg, Physikalisches Institut",
            "Juli 2025 – Sept. 2025",
            (
                "Ich habe ein Clustering-Ergebnis, das dreimal so gut war wie bei allen "
                "anderen Methoden, auf einen Indexfehler zurückgeführt, bevor es in die "
                "Analyse der Gruppe einging.",
                "Ich habe die Pipeline von hartem Clustering auf Gaußsche Mischmodelle "
                "umgestellt, sodass jeder der 84.004 Umfragedatensätze einen "
                "Unsicherheitswert erhält.",
                "Ich habe die Methoden auch danach verglichen, wie reproduzierbar ihre "
                "Ergebnisse sind.",
                "Ich habe die Pipeline um den Faktor 1,75 beschleunigt, indem jede "
                "Stichprobe nur halb so groß gezogen wird.",
            ),
        ),
        Job(
            "Data Engineer",
            "Ahana Systems and Solutions, Bangalore",
            "März 2022 – März 2024",
            (
                "Ich habe SAP-Data-Services-Pipelines für drei Unternehmenskunden "
                "entwickelt und betrieben, auch während der Monats-, Quartals- und "
                "Jahresabschlüsse einer Bank.",
                "Im zweiten Jahr habe ich das fünfköpfige SAP-Data-Services-Team "
                "geleitet und war die letzte technische Eskalationsstufe.",
                "Ich habe die Erstellungszeit von Berichten für 10 Dashboards um 60 % "
                "verkürzt, indem ich SQL-Abfragen auf Sybase IQ, Oracle und SAP HANA "
                "optimiert habe.",
                "Ich habe eine undokumentierte SAP-Landschaft übernommen, fehlerhafte "
                "Jobs wieder zum Laufen gebracht und alles dokumentiert übergeben.",
                "Ich habe fünf Produktionsserver mit 99,9 % Verfügbarkeit betrieben.",
                "Ich wurde im Februar 2023 mit dem unternehmensweiten Shining Star Award "
                "ausgezeichnet.",
            ),
        ),
        Job(
            "Praktikant Data Engineering",
            "Ahana Systems and Solutions, Bangalore",
            "Jan. 2022 – März 2022",
            (
                "Ich habe mich in SQL, SAP Data Services und die Administration von SAP "
                "BusinessObjects eingearbeitet.",
            ),
        ),
    ),
    projects=(
        Project(
            "Career Copilot",
            "Aug. 2026 – heute",
            "Ich entwickle eine lokale Plattform, die Stellenanzeigen sammelt, meine "
            "Bewerbungen verfolgt und meine Lebensläufe setzt.",
            (
                "Ich habe sie in acht Dienste aufgeteilt, darunter ein Orchestrator, ein "
                "MCP-Server, PostgreSQL und Redis.",
                "Ich beschränke erzeugte Dokumente mit einer Positivliste auf Kenntnisse "
                "aus einem geprüften Profil.",
                "Ich erstelle die PDFs mit LaTeX aus mehreren Vorlagen.",
            ),
            TAGS_COPILOT,
        ),
        Project(
            "AMAES (Masterarbeit)",
            "Jan. 2026 – März 2026",
            "Ich habe ein Tutorsystem entwickelt, das den Wissensstand prüft und einen "
            "Kurs für die Lücken erstellt.",
            (
                "Ich habe neun KI-Agenten in acht Crews entworfen, die Einstufung, "
                "Lehrplan, Texte und Qualitätsprüfung übernehmen.",
                "Ich habe drei Dienste mit eigenen PostgreSQL-Datenbanken über "
                "Redis-Events verbunden.",
                "Ich habe das System über GitHub Actions auf der Google Kubernetes "
                "Engine bereitgestellt.",
                "Meine Masterarbeit wurde mit 1,3 bewertet.",
            ),
            TAGS_AMAES,
        ),
        Project(
            "Betrugserkennung vs. AutoML",
            "Mai 2025",
            "Ich habe ein eigenes Modell zur Betrugserkennung entwickelt und mit Google "
            "Cloud AutoML verglichen.",
            (
                "Ich habe mit 1.272.524 Transaktionen und nur 1.643 Betrugsfällen "
                "gearbeitet und mich daher nicht auf die Gesamtgenauigkeit verlassen.",
                "Mein kombiniertes Modell aus Random Forest und neuronalem Netz "
                "erreichte eine ROC-AUC von 0,974.",
                "Beim von mir gewählten Schwellenwert lagen Precision bei 0,81 und "
                "Recall bei 0,28 für Betrug.",
            ),
            TAGS_FRAUD,
        ),
        Project(
            "Market Dashboard",
            "Juni 2025 – Aug. 2025",
            "Ich habe eine Plattform für Finanzanalysen mit Live-Kursen und einem "
            "Chatbot für Marktdaten entwickelt.",
            (
                "Ich habe neun Dienste entwickelt, mit MongoDB für Dokumente, Neo4j für "
                "Beziehungen und Redis für Live-Daten.",
                "Ich habe die Beziehungen zwischen Aktien als Graph gespeichert.",
                "Ich übertrage Kurse per WebSocket; ein eigener Dienst sucht darin nach "
                "Anomalien.",
            ),
            TAGS_MARKET,
        ),
        Project(
            "Waldbrand-Warnungen",
            "Apr. 2025 – Juni 2025",
            "Ich habe ein System entwickelt, das Satellitendaten der NASA zu einzelnen "
            "Bränden zusammenfasst und per E-Mail warnt.",
            (
                "Ich gruppiere Messpunkte im Umkreis von 10 km, damit jeder Brand nur "
                "einmal erscheint.",
                "Ich habe die Arbeit auf acht Dienste verteilt, die über Redis "
                "kommunizieren.",
                "Ich habe Prometheus und Grafana eingerichtet, um zu sehen, wenn keine "
                "Daten mehr ankommen.",
            ),
            TAGS_FIRE,
        ),
    ),
    skills=(
        ("SAP", "Data Services (BODS), BusinessObjects BI, S/4HANA (SLT), HANA"),
        ("Datenbanken", "SQL, Oracle 19c, Sybase IQ, PostgreSQL, Redis"),
        ("Daten", "ETL-Pipelines, Source-to-Target-Mapping, Datenherkunft, Datenqualität"),
        ("Entwicklung", "Python, Bash, FastAPI, REST-APIs"),
        ("Cloud", "AWS, GCP, Docker, Kubernetes, GitHub Actions, CI/CD"),
        ("Betrieb", "Red Hat Linux, ServiceNow, Incident Management, Prometheus, Grafana"),
        ("KI", "pandas, NumPy, scikit-learn, PyTorch, CrewAI, MCP"),
    ),
    education=(
        Job(
            "M.Sc. Applied Computer Science",
            "SRH University Heidelberg",
            "Apr. 2024 – März 2026",
            (
                "Ich habe mit der Durchschnittsnote 1,8 abgeschlossen, die Masterarbeit "
                "mit 1,3.",
            ),
        ),
        Job(
            "B.E. Maschinenbau",
            "Visvesvaraya Technological University, Bengaluru",
            "Aug. 2015 – Aug. 2020",
            (),
        ),
    ),
    certifications=(
        "AWS Certified Data Engineer – Associate (Feb. 2024)",
        "AWS Certified Solutions Architect – Associate (Aug. 2023)",
    ),
    languages=("Englisch: C1", "Deutsch: A2", "Kannada: Muttersprache"),
    contact="Am schnellsten erreichen Sie mich per E-Mail.",
    ui={
        "experience": "Erfahrung",
        "projects": "Projekte",
        "skills": "Kenntnisse",
        "education": "Ausbildung",
        "contact": "Kontakt",
        "certifications": "Zertifikate",
        "languages": "Sprachen",
        "open": "Projekt öffnen",
        "language": "English",
        "back": "zurück",
        "select": "wählen",
        "enter": "öffnen",
        "quit": "beenden",
        "launch": "Interaktive Version öffnen",
        "launch_note": "Mein Profil im Terminal erkunden. Am besten am Computer; das Laden dauert "
        "einige Sekunden.",
        "skip": "Zum Inhalt springen",
    },
)

PROFILES = {"en": ENGLISH, "de": GERMAN}
