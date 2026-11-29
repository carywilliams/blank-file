"""WGU B.S. AI Engineering (program code BSAIE, catalog 202607, guide published 4/13/2026).

Course list, competency units, competencies and the two stated prerequisites come from
the official program guide. Competency statements are paraphrased, not quoted. The term
numbers are read from the guide's Standard Path table. The mapping to this app's lessons
is this project's own work and is not endorsed by WGU.

covers     = lessons in this app that practise that competency directly
foundation = lessons that build prerequisite skill for it, without covering it"""
import re

GUIDE = "https://www.wgu.edu/online-it-degrees/ai-engineering/program-guide.html"
PDF = "https://www.wgu.edu/content/dam/wgu-65-assets/western-governors/documents/program-guides/information-technology/BSAIE.pdf"
ADMISSION = "https://www.wgu.edu/admissions/student-experience/current-applicants-it-guide.html"


def R(course, *sections):
    return {"course": course, "sections": list(sections) or None}


PY = "py-fund"
PC = "pre-calc"
OO = "py-oop"
AI = "ai-intro"
SQ = "sql-found"


def K(text, covers=(), foundation=()):
    return {"t": text, "covers": list(covers), "foundation": list(foundation)}


def C(name, cu, term, area, summary, comps, prereq="", gened=False):
    return {"id": re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"), "name": name, "cu": cu, "term": term, "area": area,
            "summary": summary, "comps": comps, "prereq": prereq, "gened": gened}


COURSES = [
    C("Introduction to AI Engineering", 3, 1, "Artificial Intelligence", "Orientation to the field: programming basics, what AI engineers do, and the maths behind the algorithms.", [
        K("Apply core programming principles: variables, functions and basic data structures.", covers=[R(PY, "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9")], foundation=[R(PY, "s1", "s10")]),
        K("Describe AI engineering and how it applies to real-world problems.", covers=[R(AI, "ai.s1")]),
        K("Explain how foundational mathematics supports algorithmic thinking in AI engineering.", covers=[R(AI, "ai.s2")], foundation=[R(PC, "pc.s3", "pc.s4")])]),
    C("Object Oriented Programming in Python", 3, 1, "Programming", "Object-oriented design in Python: inheritance, encapsulation, abstraction, polymorphism, recursion and traversing data structures.", [
        K("Apply inheritance, encapsulation and abstraction to object-oriented programming problems.", covers=[R(OO, "oo.s2", "oo.s3", "oo.s4")], foundation=[R(OO, "oo.s1")]),
        K("Apply polymorphism and recursion to object-oriented programming problems.", covers=[R(OO, "oo.s4", "oo.s5")]),
        K("Develop code that uses inheritance.", covers=[R(OO, "oo.s3")])]),
    C("Calculus I", 4, 1, "Mathematics", "Limits, derivatives, antiderivatives and basic differential equations as modelling tools.", [
        K("Examine limits and continuity to solve problems about functions.", foundation=[R(PC, "pc.s3", "pc.s6", "pc.s9")]),
        K("Apply differentiation rules to rates of change, linear approximation and optimisation.", foundation=[R(PC, "pc.s4", "pc.s5", "pc.s9")]),
        K("Evaluate definite and indefinite integrals using geometry and the Fundamental Theorem.", foundation=[R(PC, "pc.s1", "pc.s7", "pc.s8")]),
        K("Solve separable differential equations and initial value problems.", foundation=[R(PC, "pc.s7")])]),
    C("Health, Fitness, and Wellness", 4, 1, "General Education", "Foundations of health and fitness, nutrition and wellness.", [
        K("Identify factors that affect mental, emotional and social wellness."), K("Recognise how social and emotional learning competencies apply."),
        K("Recognise how disease, fitness and lifestyle affect the body."), K("Identify nutrition principles and the parts of a healthy diet.")], gened=True),
    C("Web Development Foundations", 3, 2, "Web Development", "Web pages with HTML and CSS, and debugging in web development tools.", [
        K("Create the structure of basic web documents with HTML."), K("Format pages and interfaces with CSS."), K("Resolve problems in web development environments with debugging tools.")]),
    C("Applied Probability and Statistics", 3, 2, "General Education", "Algebra, descriptive statistics, regression, correlation and probability for business and IT decisions.", [
        K("Apply probability methods to explain and solve problems."),
        K("Use basic algebra to solve equations and inequalities.", covers=[R(PC, "pc.s2")]),
        K("Use fractions, decimals and percentages to evaluate expressions.", covers=[R(PC, "pc.s1")]),
        K("Evaluate single-variable data with graphs and numerical measures."),
        K("Evaluate two-variable relationships with correlation and regression.", foundation=[R(PC, "pc.s4")]),
        K("Evaluate two-variable relationships with visual displays and numerical measures.")], gened=True),
    C("Calculus II for Engineers", 3, 2, "Mathematics", "Further integration, sequences and series, differential equations, and parametric and polar coordinates.", [
        K("Apply sequences, series and convergence tests to engineering problems.", foundation=[R(PC, "pc.s9")]),
        K("Apply integration and numerical approximation to model engineering problems."),
        K("Apply separable equations, parametric equations and polar coordinates to represent systems.", foundation=[R(PC, "pc.s8")])]),
    C("Data Management - Foundations", 3, 2, "Data Management", "Conceptual, logical and physical data modelling, SQL tables and normalisation.", [
        K("Define primary and foreign keys in data normalisation.", covers=[R(SQ, "sq.s3")]),
        K("Determine how to run queries that create and manipulate relational data.", covers=[R(SQ, "sq.s1", "sq.s2")]),
        K("Explain database attributes, tables and SQL commands.", foundation=[R(SQ, "sq.s1", "sq.s3")])]),
    C("Network and Security - Foundations", 3, 2, "Network and Security", "Basic networking concepts and security principles.", [
        K("Apply network security concepts for continuity, data access and confidentiality."), K("Identify basic network systems and networking concepts."), K("Identify solutions for compliance with security guidance.")]),
    C("Version Control", 1, 3, "Full Stack Engineering", "Publishing, retrieving, branching and cloning to maintain source code.", [
        K("Implement version control processes and solutions that maintain source code.")]),
    C("Calculus III for Engineers", 3, 3, "Mathematics", "Calculus in several dimensions and vector analysis.", [
        K("Analyse vector fields with line, surface and volume integrals."), K("Apply multivariable differentiation to optimisation and modelling."), K("Apply two- and three-dimensional vector operations to engineering problems.")]),
    C("AI Engineering with C#", 3, 3, "Software Development", "From Python to C#: application logic, user interface, input and output, and calling external AI services.", [
        K("Apply programming logic and user interface elements to C# applications.", foundation=[R(PY, "s5", "s6", "s9")]),
        K("Implement basic input, event handling and output in C# applications."),
        K("Integrate external AI libraries or services into a C# application.")]),
    C("Composition: Successful Self-Expression", 3, 3, "General Education", "Professional writing, research and referencing.", [
        K("Write messages in language suited to cross-cultural communication."), K("Use research to support a position."), K("Include personal voice in writing."), K("Find credible sources."),
        K("Choose a communication approach for a situation."), K("Produce a correctly formatted reference list."), K("Write professionally for a given scenario.")], gened=True),
    C("Azure AI Fundamentals", 3, 4, "Artificial Intelligence", "AI concepts and their implementation in Microsoft Azure services; prepares for the AI-900 certification.", [
        K("Describe common AI workloads and responsible use.", foundation=[R(AI, "ai.s1")]),
        K("Explain basic machine learning principles and how they work on Azure.", foundation=[R(AI, "ai.s1", "ai.s2")]),
        K("Identify Azure AI services for computer vision, language and generative AI.")]),
    C("Linear Algebra for Engineers", 3, 4, "Mathematics", "Matrix methods, vector spaces, transformations and eigen-analysis.", [
        K("Analyse vector spaces, bases and transformations to represent multidimensional data.", foundation=[R(AI, "ai.s2")]),
        K("Apply matrix methods to solve systems of equations.", foundation=[R(PC, "pc.s2")]),
        K("Determine eigenvalues, eigenvectors and factorisations for stability, optimisation and feature extraction.")]),
    C("Data Structures and Algorithms I", 4, 4, "Computer Science", "Dynamic data structures (lists, stacks, queues, trees, hash tables), abstract data types and algorithm analysis.", [
        K("Apply algorithms to desired outcomes using big-O time and space complexity."),
        K("Determine how data structure types affect operations in applications and data stores.", foundation=[R(PY, "s7", "s8"), R(OO, "oo.s4", "oo.s5")]),
        K("Explain the use, logic and structure of algorithms.", foundation=[R(PY, "s6", "s9"), R(OO, "oo.s5")])]),
    C("Discrete Mathematics II", 4, 4, "General Education", "Algorithm analysis, number theory, recursion, counting, probability and finite-state machines.", [
        K("Analyse linear algorithms and their big-O estimates."), K("Analyse problems with discrete probability or Bayesian methods."),
        K("Analyse recursive algorithms using induction.", foundation=[R(OO, "oo.s5")]), K("Analyse how number theory supports cryptography."),
        K("Determine computational models using deterministic and nondeterministic finite-state machines."), K("Solve problems using counting principles.")],
      prereq="Discrete Mathematics I (stated in the guide)", gened=True),
    C("Applied Discrete Mathematics", 3, 3, "Mathematics", "Logic, Boolean algebra, graphs and modular arithmetic applied to technology.", [
        K("Analyse real-world systems using models of mathematical structure."), K("Apply logic and Boolean algebra to interpret systems.", foundation=[R(PY, "s4", "s5")]),
        K("Apply modular arithmetic and number theory to describe technological systems."), K("Create problem-solving models using combinatorics, probability and graph theory.")]),
    C("Data Structures and Algorithms II", 4, 5, "Computer Science", "Graphs, hashing, self-adjusting structures, dynamic programming and NP-completeness, implemented in Python.", [
        K("Create applications that use non-linear data structures.", foundation=[R(OO, "oo.s5")]), K("Evaluate computational complexity theories for specific scenarios."),
        K("Evaluate the space and time complexity of self-adjusting data structures."), K("Incorporate dictionaries and sets to organise data into key-value pairs.", foundation=[R(PY, "s8")]),
        K("Write code that uses hashing to search."), K("Write code that uses self-adjusting heuristics to improve performance.")],
      prereq="Data Structures and Algorithms I and Discrete Mathematics II (stated in the guide)"),
    C("Big Data Foundations", 4, 5, "Data Science", "Big data concepts, tools, storage architectures and processing design.", [
        K("Design big data processing to meet business requirements."), K("Design data architecture to meet business requirements."), K("Identify a data architecture suited to organisational needs.")]),
    C("Advanced C#", 3, 6, "Software Development", "Advanced C# features, core .NET libraries, asynchronous programming and automated testing.", [
        K("Apply advanced C# constructs to develop applications."), K("Apply core .NET libraries to build robust applications."), K("Write automated unit tests.")]),
    C("Introduction to Communication: Connecting with Others", 3, 6, "General Education", "Professional communication across contexts and audiences.", [
        K("Adapt communication style to audience and setting."), K("Apply strategies for handling conflict."), K("Apply strategies for influencing others.")], gened=True),
    C("Ethical Engineering", 3, 6, "General Education", "Ethical, professional and societal responsibilities of engineering.", [
        K("Use ethical decision frameworks to resolve engineering dilemmas.", foundation=[R(AI, "ai.s1")]), K("Apply professional codes of ethics to real and historical cases."),
        K("Assess the societal, economic, environmental and global effects of engineering decisions.")], gened=True),
    C("Computer Architecture", 3, 6, "Computer Science", "Organisation and architecture of computer systems: processors, memory, input and output, multiprocessors.", [
        K("Analyse architecture choices that affect information system solutions."), K("Analyse the purpose of the operating system and how it interacts with architecture."),
        K("Assess how hardware and software design choices affect cost, performance and quality."), K("Evaluate architecture characteristics against business objectives."),
        K("Evaluate the performance of hardware and software interaction.")]),
    C("Fundamentals of Information Security", 3, 6, "Secure Systems Analysis & Design", "Information security terminology, principles, vulnerabilities and countermeasures.", [
        K("Identify cybersecurity guidelines related to privacy and compliance."), K("Identify security principles, policies and methods for protecting assets."),
        K("Identify security requirements based on confidentiality, integrity and availability.")]),
    C("C# .NET Back End Development", 3, 7, "Software Development", "ASP.NET back-end services: RESTful APIs, unit testing, deployment, logging and monitoring.", [
        K("Build unit tests that validate back-end behaviour in typical and edge conditions."), K("Configure .NET applications for deployment, logging and metrics."),
        K("Construct RESTful ASP.NET services that meet functional and non-functional requirements.")]),
    C("American Politics and the US Constitution", 3, 8, "General Education", "US representative government and constitutional rights.", [
        K("Explain how competing ideologies shaped US government."), K("Examine how parties, citizens and organisations shape elections and political processes."),
        K("Assess how media, public opinion and political discourse affect democracy."), K("Examine the tension between liberty, public order and states' rights."),
        K("Explain how the structure and powers of government produce public policy.")], gened=True),
    C("Machine Learning DevOps", 2, 8, "Data Science", "Automating and monitoring the deployment of machine learning models.", [
        K("Implement an automated machine learning solution with continuous integration and deployment."), K("Implement an end-to-end machine learning pipeline.", foundation=[R(AI, "ai.s1")])]),
    C("Natural Language Processing for AI Engineers", 3, 8, "Artificial Intelligence", "Building and evaluating language-processing solutions.", [
        K("Apply sequence and transformer models to language tasks."), K("Evaluate language models for accuracy, bias and reliability."), K("Implement text preprocessing and word embeddings.")]),
    C("General Chemistry I", 3, 8, "General Science", "Atomic structure, bonding, reactions, acids and bases, solutions and nuclear reactions.", [
        K("Use energy and entropy concepts to describe systems."), K("Explain the processes and products of nuclear reactions."), K("Identify patterns in the properties of matter based on atomic structure.")], gened=True),
    C("Introduction to Systems Thinking and Applications", 3, 5, "General Education", "A systems-based approach to analysing complex problems.", [
        K("Analyse complex problems and solutions using systems thinking."), K("Apply core systems thinking principles to a scenario."), K("Design a solution to a complex problem using systems thinking.")],
      prereq="None required; general education mathematics is preferred", gened=True),
    C("Mathematics of AI", 3, 5, "Mathematics", "Calculus, linear algebra, probability, statistics and optimisation applied to machine learning systems.", [
        K("Apply mathematical concepts to analyse and implement machine learning algorithms.", foundation=[R(AI, "ai.s2")]),
        K("Apply linear algebra, including factorisation and vector spaces, to analyse convergence in models."),
        K("Apply multivariable calculus and optimisation to analyse gradients, loss surfaces and performance.", foundation=[R(AI, "ai.s2")]),
        K("Apply probability, statistics and information theory to evaluate generalisation, uncertainty and performance.")]),
    C("Machine Learning", 3, 7, "Data Science", "The end-to-end process of analysing data with machine learning.", [
        K("Describe supervised and unsupervised learning algorithms.", foundation=[R(AI, "ai.s1")]), K("Choose classification algorithms for datasets."), K("Choose clustering algorithms for datasets."),
        K("Choose regression algorithms for datasets."), K("Evaluate the performance of machine learning algorithms.", foundation=[R(AI, "ai.s2")]), K("Evaluate data preprocessing strategies for feature selection.")]),
    C("Computer Systems for AI", 3, 7, "Artificial Intelligence", "How hardware and software work together for AI training, inference and deployment.", [
        K("Analyse how modern computer architectures support AI workloads."), K("Design systems for AI applications."), K("Evaluate the resource requirements of AI models against organisational needs.")]),
    C("Deep Learning for AI Engineers", 3, 7, "Artificial Intelligence", "Designing, optimising and evaluating deep learning solutions.", [
        K("Apply deep neural networks to engineering problems.", foundation=[R(AI, "ai.s2")]), K("Apply optimisation and fine-tuning to improve model performance."),
        K("Recommend architectures and frameworks based on hardware, scale and constraints."), K("Interpret ethical issues such as environmental impact, bias, fairness and interpretability.")]),
    C("Data and Information Governance", 2, 7, "Data Analytics", "Policies, procedures and stewardship for managing data across its life cycle.", [
        K("Evaluate governance components to find gaps in data quality and management."), K("Recommend governance policies, standards and procedures.")]),
    C("General Chemistry I Lab", 1, 8, "General Science", "Chemistry experiments, protocols and scientific reporting.", [
        K("Conduct chemistry experiments to answer questions scientifically.")], gened=True),
    C("Software Engineering", 4, 9, "Information Technology Management", "Software engineering processes: models, requirements, design and quality.", [
        K("Analyse the objectives, scope and organisational impact of software systems."), K("Create test cases for quality assurance."),
        K("Determine the best software design for given requirements.", foundation=[R(OO, "oo.s3", "oo.s4")]), K("Identify the costs and impacts of design changes.")]),
    C("Computer Vision for AI Engineers", 3, 9, "Artificial Intelligence", "Designing, implementing and deploying computer vision solutions.", [
        K("Apply convolutional models to detection, classification and segmentation."), K("Identify techniques for selecting, processing and generating training data."),
        K("Recommend tools and deployment strategies for vision models.")]),
    C("Applied AI Engineering", 3, 9, "Artificial Intelligence", "Capstone: design, validate and deploy an ethical AI system.", [
        K("Deploy AI systems to production with cloud services, containers, automated delivery and monitoring."),
        K("Develop an ethical AI solution that integrates data engineering, machine learning and software engineering."), K("Refine AI applications through systematic testing and evaluation metrics.")]),
]

# Subjects in this app, in the order they are studied, and what is planned after them.
TRACK = [PC, PY, OO, AI, SQ]
PLANNED = ["Calculus I", "Version Control", "Calculus II and III", "Data Structures and Algorithms", "Discrete Mathematics", "Linear Algebra", "C# and .NET", "Remaining AI Engineering subjects"]


def build(courses, errors):
    total = sum(c["cu"] for c in COURSES)
    if len(COURSES) != 40 or total != 121:
        errors.append("wgu: expected 40 courses and 121 CUs, got %d and %d" % (len(COURSES), total))
    if len({c["id"] for c in COURSES}) != len(COURSES):
        errors.append("wgu: duplicate course ids")
    for c in COURSES:
        for k in c["comps"]:
            for ref in k["covers"] + k["foundation"]:
                course = courses.get(ref["course"])
                if not course:
                    errors.append("wgu: %s maps to unknown subject %s" % (c["name"], ref["course"]))
                    continue
                ids = {s["id"] for s in course["sections"]}
                for sid in ref["sections"] or []:
                    if sid not in ids:
                        errors.append("wgu: %s maps to unknown section %s" % (c["name"], sid))
    return {"program": "Bachelor of Science, AI Engineering", "school": "WGU School of Technology", "code": "BSAIE", "catalog": "202607", "published": "4/13/2026",
            "guide": GUIDE, "pdf": PDF, "admissionUrl": ADMISSION, "totalCU": total, "minCUPerTerm": 12, "track": TRACK, "planned": PLANNED,
            "admission": [
                "A high school diploma or equivalent.",
                "Option 1: college transcripts with a GPA of at least 2.25, a precalculus course from a WGU-approved third-party provider passed with C or better (with verifiable proof), and prior programming coursework equivalent to AP Computer Science A at 3 or higher, or an approved equivalent course.",
                "Option 2: a high school GPA of at least 2.75, a B or better in a high school advanced mathematics course (precalculus or higher), and the same programming requirement.",
                "The admissions page also mentions taking precalculus plus Introduction to Python Programming or Foundations of Coding through WGU Academy before enrolling."],
            "admissionNote": "Studying here does not satisfy an admission requirement or earn credit. It prepares you to pass the approved courses and, later, WGU's own assessments quickly. Confirm the current requirements and approved providers with a WGU enrollment counselor.",
            "courses": COURSES}
