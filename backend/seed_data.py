"""Starter catalogue inserted the first time the server runs.

Titles, authors, editions, publishers and years describe real books. Prices (in Pakistani rupees, stored as 1/100 of a rupee), stock
levels and descriptions are this store's own. Programme tags say which degree a book
is commonly recommended for: cs, math, physics, eng.
"""
import re
import unicodedata


def slugify(text: str) -> str:
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")[:80].strip("-")


def pdf_price(print_cents: int) -> int:
    """PDF editions cost about 60% of print, rounded to the nearest 10 PKR (at least 100 PKR)."""
    return max(10_000, round(print_cents * 0.6 / 1000) * 1000)


def _book(subject, title, authors, edition, publisher, year, topic, level, programs, price,
          description, *, subtitle="", stock=24, featured=False, pdf=True):
    surname = authors.split(",")[0].strip().split(" ")[-1]
    return {
        "slug": slugify(f"{title} {surname}"),
        "title": title,
        "subtitle": subtitle,
        "authors": authors,
        "edition": edition,
        "publisher": publisher,
        "year": year,
        "subject": subject,
        "topic": topic,
        "level": level,
        "programs": programs,
        "description": description,
        "print_cents": price,
        "pdf_cents": pdf_price(price) if pdf else None,
        "stock": stock,
        "cover": "",
        "featured": 1 if featured else 0,
    }


def _section(subject, rows):
    return [_book(subject, *row[:10], **(row[10] if len(row) > 10 else {})) for row in rows]


I, M, A, G = "Introductory", "Intermediate", "Advanced", "General readers"
F = {"featured": True}

COMPUTER_SCIENCE = _section("Computer Science", [
    ("Introduction to Algorithms", "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein",
     "4th edition", "MIT Press", 2022, "Algorithms", M, "cs", 50000,
     "The standard university reference on algorithms. Sorting, data structures, graph algorithms, dynamic "
     "programming, greedy methods and NP-completeness, each with pseudocode and careful proofs of correctness "
     "and running time.", {**F, "stock": 40}),
    ("Structure and Interpretation of Computer Programs", "Harold Abelson, Gerald Jay Sussman, Julie Sussman",
     "2nd edition", "MIT Press", 1996, "Programming fundamentals", I, "cs", 25000,
     "A classic first course in computer science. Uses Scheme to teach abstraction, recursion, higher-order "
     "functions, state and interpreters, and shows how large programs are built from simple parts.", F),
    ("Computer Systems: A Programmer's Perspective", "Randal E. Bryant, David R. O'Hallaron",
     "3rd edition", "Pearson", 2015, "Computer systems", M, "cs,eng", 60000,
     "Explains how programs really run: data representation, x86-64 machine code, the memory hierarchy, "
     "linking, processes, virtual memory, networking and concurrency, seen from a C programmer's point of view.", F),
    ("Operating System Concepts", "Abraham Silberschatz, Peter Baer Galvin, Greg Gagne",
     "10th edition", "Wiley", 2018, "Operating systems", M, "cs", 55000,
     "The widely used operating systems text, known as the dinosaur book. Processes and threads, CPU scheduling, "
     "synchronisation, deadlocks, memory management, file systems and security, with Linux and Windows examples.", F),
    ("Computer Networking: A Top-Down Approach", "James F. Kurose, Keith W. Ross",
     "8th edition", "Pearson", 2020, "Networking", M, "cs,eng", 55000,
     "Starts at the application layer with HTTP, DNS and email, then works down through TCP, IP routing, link "
     "layers and wireless networks. Includes chapters on network security and management.", F),
    ("Database System Concepts", "Abraham Silberschatz, Henry F. Korth, S. Sudarshan",
     "7th edition", "McGraw-Hill", 2019, "Databases", M, "cs", 55000,
     "The relational model, SQL, database design and normalisation, storage and indexing, query processing, "
     "transactions and recovery, with chapters on distributed and big-data systems.", F),
    ("Computer Organization and Design: The Hardware/Software Interface", "David A. Patterson, John L. Hennessy",
     "RISC-V edition, 2nd edition", "Morgan Kaufmann", 2020, "Computer architecture", M, "cs,eng", 45000,
     "How a processor works, from instruction sets and computer arithmetic to pipelining, caches and "
     "parallel hardware, taught with the open RISC-V architecture.", F),
    ("Introduction to the Theory of Computation", "Michael Sipser",
     "3rd edition", "Cengage", 2012, "Theory of computation", M, "cs,math", 40000,
     "Automata, regular and context-free languages, Turing machines, decidability and complexity theory, with "
     "the intuition behind each proof explained before the formal argument.", F),
    ("Artificial Intelligence: A Modern Approach", "Stuart Russell, Peter Norvig",
     "4th edition", "Pearson", 2020, "Artificial intelligence", M, "cs", 65000,
     "The leading AI textbook: search, logic, planning, probabilistic reasoning, machine learning, deep "
     "learning, natural language processing, robotics and the ethics of AI.", F),
    ("The C Programming Language", "Brian W. Kernighan, Dennis M. Ritchie",
     "2nd edition", "Prentice Hall", 1988, "Programming languages", I, "cs,eng", 20000,
     "Written by the creators of C. A short, precise tour of the language and its standard library that "
     "remains the classic introduction.", F),
    ("Compilers: Principles, Techniques, and Tools", "Alfred V. Aho, Monica S. Lam, Ravi Sethi, Jeffrey D. Ullman",
     "2nd edition", "Pearson", 2006, "Compilers", A, "cs", 50000,
     "The dragon book. Lexical analysis, parsing, syntax-directed translation, intermediate code, "
     "optimisation and code generation."),
    ("Algorithms", "Robert Sedgewick, Kevin Wayne",
     "4th edition", "Addison-Wesley", 2011, "Algorithms", I, "cs", 35000,
     "A practical algorithms course in Java: sorting, searching, graphs and strings, with working code and "
     "experiments on real data."),
    ("The Algorithm Design Manual", "Steven S. Skiena",
     "3rd edition", "Springer", 2020, "Algorithms", M, "cs", 30000,
     "Part practical guide to designing algorithms, part catalogue of common problems and how to solve them. "
     "Popular for interview preparation."),
    ("Algorithm Design", "Jon Kleinberg, Éva Tardos",
     "1st edition", "Pearson", 2005, "Algorithms", M, "cs", 40000,
     "Teaches algorithm design through real problems: greedy algorithms, divide and conquer, dynamic "
     "programming, network flow and approximation algorithms."),
    ("Modern Operating Systems", "Andrew S. Tanenbaum, Herbert Bos",
     "4th edition", "Pearson", 2014, "Operating systems", M, "cs", 45000,
     "Processes, memory, file systems, input/output and security, with detailed case studies of Linux, "
     "Android and Windows."),
    ("Operating Systems: Three Easy Pieces", "Remzi H. Arpaci-Dusseau, Andrea C. Arpaci-Dusseau",
     "Version 1.00", "Arpaci-Dusseau Books", 2018, "Operating systems", I, "cs", 20000,
     "A readable introduction organised around three ideas: virtualisation, concurrency and persistence. "
     "The authors also publish the chapters free to read online."),
    ("Computer Architecture: A Quantitative Approach", "John L. Hennessy, David A. Patterson",
     "6th edition", "Morgan Kaufmann", 2017, "Computer architecture", A, "cs,eng", 55000,
     "The advanced companion to Computer Organization and Design: the memory hierarchy, instruction-level, "
     "data-level and thread-level parallelism, and domain-specific architectures."),
    ("Software Engineering", "Ian Sommerville",
     "10th edition", "Pearson", 2015, "Software engineering", M, "cs", 40000,
     "Software processes, agile methods, requirements, system modelling, architecture, testing and evolution, "
     "with chapters on dependability and security."),
    ("Clean Code", "Robert C. Martin",
     "1st edition", "Prentice Hall", 2008, "Software engineering", I, "cs", 20000,
     "Guidelines for writing code that other people can read and change: naming, functions, comments, error "
     "handling, testing and refactoring, illustrated with Java examples.",
     {"subtitle": "A Handbook of Agile Software Craftsmanship"}),
    ("Design Patterns", "Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides",
     "1st edition", "Addison-Wesley", 1994, "Software design", M, "cs", 25000,
     "The Gang of Four catalogue of 23 object-oriented design patterns, with the problem each one solves and "
     "the trade-offs involved.", {"subtitle": "Elements of Reusable Object-Oriented Software"}),
    ("The Pragmatic Programmer", "David Thomas, Andrew Hunt",
     "20th anniversary edition", "Addison-Wesley", 2019, "Software engineering", I, "cs", 20000,
     "Practical advice on the craft of programming, from avoiding duplication and estimating work to "
     "debugging, testing and working in teams."),
    ("Designing Data-Intensive Applications", "Martin Kleppmann",
     "1st edition", "O'Reilly Media", 2017, "Distributed systems", A, "cs", 25000,
     "How databases, caches, queues and stream processors work under the hood, and the trade-offs in "
     "replication, partitioning, transactions and consistency."),
    ("Deep Learning", "Ian Goodfellow, Yoshua Bengio, Aaron Courville",
     "1st edition", "MIT Press", 2016, "Machine learning", A, "cs,math", 35000,
     "The mathematical foundations of deep learning: linear algebra and probability background, feedforward "
     "and convolutional networks, sequence models, optimisation and regularisation."),
    ("Pattern Recognition and Machine Learning", "Christopher M. Bishop",
     "1st edition", "Springer", 2006, "Machine learning", A, "cs,math", 40000,
     "A thorough Bayesian treatment of machine learning: linear models, kernel methods, graphical models, "
     "mixture models, expectation-maximisation and approximate inference."),
    ("Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow", "Aurélien Géron",
     "3rd edition", "O'Reilly Media", 2022, "Machine learning", M, "cs", 30000,
     "A project-based introduction to machine learning in Python, from preparing data and classic models to "
     "deep neural networks and deployment."),
    ("Python Crash Course", "Eric Matthes",
     "3rd edition", "No Starch Press", 2023, "Programming fundamentals", I, "cs,eng", 20000,
     "A fast-paced beginner's guide to Python: variables, lists, functions, classes, files and testing, "
     "followed by three hands-on projects."),
    ("Effective Java", "Joshua Bloch",
     "3rd edition", "Addison-Wesley", 2017, "Programming languages", M, "cs", 25000,
     "90 short, focused items on writing clear, correct and efficient Java, covering generics, lambdas, "
     "streams, concurrency and API design."),
    ("Eloquent JavaScript", "Marijn Haverbeke",
     "3rd edition", "No Starch Press", 2018, "Programming languages", I, "cs", 20000,
     "An introduction to programming through JavaScript, covering the language, the browser and Node.js with "
     "exercises and small projects."),
    ("Code: The Hidden Language of Computer Hardware and Software", "Charles Petzold",
     "2nd edition", "Microsoft Press", 2022, "Computer systems", G, "cs", 20000,
     "Builds a working computer in the reader's mind, starting from Morse code and light switches and ending "
     "with processors, memory and software."),
    ("Understanding Cryptography", "Christof Paar, Jan Pelzl",
     "1st edition", "Springer", 2010, "Security", M, "cs,math", 30000,
     "A textbook for students and practitioners covering block ciphers, AES, public-key cryptography, elliptic "
     "curves, digital signatures and key establishment."),
    ("Cracking the Coding Interview", "Gayle Laakmann McDowell",
     "6th edition", "CareerCup", 2015, "Careers", G, "cs", 20000,
     "189 programming interview questions with solutions, plus advice on how technical interviews work and "
     "how to prepare for them.", {"pdf": False, "stock": 4}),
])

MATHEMATICS = _section("Mathematics", [
    ("Calculus: Early Transcendentals", "James Stewart, Daniel Clegg, Saleem Watson",
     "9th edition", "Cengage", 2020, "Calculus", I, "math,cs,physics,eng", 75000,
     "The most widely used calculus text: limits, derivatives, integrals, series, vectors and multivariable "
     "calculus, with a very large set of worked examples and exercises.", {**F, "stock": 50}),
    ("Introduction to Linear Algebra", "Gilbert Strang",
     "5th edition", "Wellesley-Cambridge Press", 2016, "Linear algebra", I, "math,cs,eng,physics", 40000,
     "Vectors, matrices, elimination, vector spaces, orthogonality, determinants, eigenvalues and the singular "
     "value decomposition, written to accompany Strang's well-known MIT course.", F),
    ("Discrete Mathematics and Its Applications", "Kenneth H. Rosen",
     "8th edition", "McGraw-Hill", 2018, "Discrete mathematics", I, "cs,math", 60000,
     "The standard discrete maths course for computing students: logic, proofs, sets, counting, relations, "
     "graphs, trees and Boolean algebra.", F),
    ("Principles of Mathematical Analysis", "Walter Rudin",
     "3rd edition", "McGraw-Hill", 1976, "Real analysis", A, "math", 50000,
     "Known as Baby Rudin: a concise, rigorous treatment of the real numbers, metric spaces, sequences, "
     "continuity, differentiation, Riemann-Stieltjes integration and series of functions.", F),
    ("Linear Algebra Done Right", "Sheldon Axler",
     "3rd edition", "Springer", 2015, "Linear algebra", M, "math", 25000,
     "A second course in linear algebra centred on vector spaces and linear maps, with determinants left "
     "until the end.", F),
    ("Understanding Analysis", "Stephen Abbott",
     "2nd edition", "Springer", 2015, "Real analysis", M, "math", 25000,
     "A friendly first course in real analysis that motivates each idea with a question before proving it.", F),
    ("Abstract Algebra", "David S. Dummit, Richard M. Foote",
     "3rd edition", "Wiley", 2004, "Abstract algebra", A, "math", 65000,
     "A comprehensive algebra text covering groups, rings, modules, fields and Galois theory, with a large "
     "collection of exercises.", F),
    ("Elementary Differential Equations and Boundary Value Problems",
     "William E. Boyce, Richard C. DiPrima, Douglas B. Meade",
     "11th edition", "Wiley", 2017, "Differential equations", I, "math,physics,eng", 55000,
     "First- and second-order equations, systems, Laplace transforms, series solutions, Fourier series and "
     "boundary value problems, with modelling applications.", F),
    ("A First Course in Probability", "Sheldon Ross",
     "10th edition", "Pearson", 2018, "Probability", I, "math,cs,eng", 50000,
     "Combinatorics, conditional probability, random variables, joint distributions, limit theorems and "
     "simulation, illustrated with many worked examples.", F),
    ("How to Prove It", "Daniel J. Velleman",
     "3rd edition", "Cambridge University Press", 2019, "Proofs", I, "math,cs", 20000,
     "Teaches how to read and write proofs: logic, sets, relations, functions and induction, with "
     "step-by-step proof strategies.", {**F, "subtitle": "A Structured Approach"}),
    ("Calculus", "Michael Spivak",
     "4th edition", "Publish or Perish", 2008, "Calculus", A, "math", 40000,
     "Calculus developed rigorously from the axioms of the real numbers. A demanding, much-loved book for "
     "students who want to understand why the theorems are true.", {**F, "stock": 3}),
    ("Advanced Engineering Mathematics", "Erwin Kreyszig",
     "10th edition", "Wiley", 2011, "Engineering mathematics", M, "eng,physics,math", 70000,
     "Differential equations, linear algebra, vector calculus, Fourier analysis, PDEs, complex analysis, "
     "numerical methods and statistics in one reference used across engineering degrees.", F),
    ("Thomas' Calculus", "Joel Hass, Christopher Heil, Maurice D. Weir",
     "14th edition", "Pearson", 2017, "Calculus", I, "math,eng,physics", 65000,
     "Single and multivariable calculus with an emphasis on clear explanation and applications in science "
     "and engineering."),
    ("Topology", "James R. Munkres",
     "2nd edition", "Prentice Hall", 2000, "Topology", M, "math", 45000,
     "General topology (continuity, connectedness, compactness, countability and separation) followed by an "
     "introduction to algebraic topology and the fundamental group."),
    ("Introduction to Probability", "Joseph K. Blitzstein, Jessica Hwang",
     "2nd edition", "CRC Press", 2019, "Probability", I, "math,cs", 35000,
     "Based on Harvard's Stat 110 course: develops probability through stories and strategies, with R and "
     "Python code and many exercises."),
    ("Book of Proof", "Richard Hammack",
     "3rd edition", "Richard Hammack", 2018, "Proofs", I, "math", 15000,
     "An introduction to the language and techniques of proof: direct proof, contrapositive, contradiction, "
     "induction and counting. The author also offers it free to read online."),
    ("Concrete Mathematics", "Ronald L. Graham, Donald E. Knuth, Oren Patashnik",
     "2nd edition", "Addison-Wesley", 1994, "Discrete mathematics", A, "cs,math", 35000,
     "Sums, recurrences, integer functions, binomial coefficients, generating functions and asymptotics: the "
     "mathematics behind the analysis of algorithms.", {"subtitle": "A Foundation for Computer Science"}),
    ("Mathematics for Computer Science", "Eric Lehman, F. Thomson Leighton, Albert R. Meyer",
     "2017 revision", "MIT OpenCourseWare", 2017, "Discrete mathematics", I, "cs,math", 15000,
     "The text for MIT's 6.042 course: proofs, number theory, graph theory, counting and probability, written "
     "for computer science students. Openly licensed by its authors."),
    ("Numerical Analysis", "Richard L. Burden, J. Douglas Faires, Annette M. Burden",
     "10th edition", "Cengage", 2015, "Numerical methods", M, "math,cs,eng", 55000,
     "Root finding, interpolation, numerical integration, solving ODEs, linear systems and eigenvalue "
     "problems, with algorithms and error analysis."),
    ("Visual Complex Analysis", "Tristan Needham",
     "1st edition", "Oxford University Press", 1997, "Complex analysis", M, "math,physics", 30000,
     "Explains complex analysis through geometry and pictures rather than calculation alone, from Möbius "
     "transformations to Cauchy's theorems."),
    ("Mathematics for Machine Learning", "Marc Peter Deisenroth, A. Aldo Faisal, Cheng Soon Ong",
     "1st edition", "Cambridge University Press", 2020, "Applied mathematics", M, "cs,math", 20000,
     "The linear algebra, analytic geometry, calculus, probability and optimisation needed for machine "
     "learning, applied to regression, PCA, mixture models and support vector machines."),
    ("All of Statistics", "Larry Wasserman",
     "1st edition", "Springer", 2004, "Statistics", M, "math,cs", 35000,
     "A fast tour of probability and statistical inference, including the bootstrap, nonparametric methods "
     "and classification, for students in computer science and related fields.",
     {"subtitle": "A Concise Course in Statistical Inference"}),
])

PHYSICS = _section("Physics", [
    ("Fundamentals of Physics", "David Halliday, Robert Resnick, Jearl Walker",
     "11th edition", "Wiley", 2018, "Introductory physics", I, "physics,eng,cs", 75000,
     "The classic calculus-based introductory physics text: mechanics, waves, thermodynamics, "
     "electromagnetism, optics and modern physics, with extensive problem sets.", {**F, "stock": 45}),
    ("University Physics with Modern Physics", "Hugh D. Young, Roger A. Freedman",
     "15th edition", "Pearson", 2019, "Introductory physics", I, "physics,eng", 75000,
     "A complete first-year physics course with a consistent problem-solving method, from Newtonian mechanics "
     "to quantum mechanics and particle physics.", F),
    ("Introduction to Electrodynamics", "David J. Griffiths",
     "4th edition", "Cambridge University Press", 2017, "Electromagnetism", M, "physics,eng", 40000,
     "The favourite undergraduate electromagnetism text: vector calculus, electrostatics, magnetostatics, "
     "Maxwell's equations, radiation and relativity, in a clear conversational style.", F),
    ("Introduction to Quantum Mechanics", "David J. Griffiths, Darrell F. Schroeter",
     "3rd edition", "Cambridge University Press", 2018, "Quantum mechanics", M, "physics", 40000,
     "The Schrödinger equation, the formalism of quantum mechanics, angular momentum and spin, identical "
     "particles and approximation methods, at the undergraduate level.", F),
    ("Classical Mechanics", "John R. Taylor",
     "1st edition", "University Science Books", 2005, "Classical mechanics", M, "physics", 50000,
     "Newtonian mechanics through to Lagrangian and Hamiltonian methods, oscillations, rigid bodies and chaos, "
     "written for second- and third-year undergraduates.", F),
    ("The Feynman Lectures on Physics", "Richard P. Feynman, Robert B. Leighton, Matthew Sands",
     "New Millennium edition, 3-volume set", "Basic Books", 2011, "Introductory physics", M, "physics", 100000,
     "Feynman's celebrated lectures to Caltech undergraduates: mechanics, radiation and heat (Vol. I), "
     "electromagnetism and matter (Vol. II) and quantum mechanics (Vol. III).", {**F, "pdf": False, "stock": 12}),
    ("An Introduction to Thermal Physics", "Daniel V. Schroeder",
     "1st edition", "Addison-Wesley", 2000, "Thermal physics", M, "physics", 35000,
     "Thermodynamics and statistical mechanics taught together, with applications from engines and "
     "refrigerators to stars, semiconductors and Bose-Einstein condensation.", F),
    ("Mathematical Methods in the Physical Sciences", "Mary L. Boas",
     "3rd edition", "Wiley", 2005, "Mathematical physics", M, "physics,eng,math", 55000,
     "The maths toolkit for physics and engineering students: series, complex numbers, linear algebra, vector "
     "analysis, Fourier series, ODEs, special functions and PDEs.", F),
    ("Physics for Scientists and Engineers", "Raymond A. Serway, John W. Jewett",
     "10th edition", "Cengage", 2018, "Introductory physics", I, "physics,eng", 65000,
     "Calculus-based physics for science and engineering students, with worked examples built around a "
     "structured analysis-model approach."),
    ("Classical Mechanics", "Herbert Goldstein, Charles P. Poole, John L. Safko",
     "3rd edition", "Addison-Wesley", 2001, "Classical mechanics", A, "physics", 55000,
     "The standard graduate text on variational principles, Lagrangian and Hamiltonian mechanics, rigid-body "
     "motion, canonical transformations and continuous systems."),
    ("Modern Quantum Mechanics", "J. J. Sakurai, Jim Napolitano",
     "3rd edition", "Cambridge University Press", 2020, "Quantum mechanics", A, "physics", 45000,
     "A graduate course that begins with Stern-Gerlach experiments and Dirac notation, then covers dynamics, "
     "angular momentum, symmetries, perturbation theory and scattering."),
    ("Classical Electrodynamics", "John David Jackson",
     "3rd edition", "Wiley", 1998, "Electromagnetism", A, "physics", 90000,
     "The definitive graduate reference on electromagnetism: boundary-value problems, multipoles, waveguides, "
     "radiation, special relativity and the dynamics of charged particles.", {"stock": 0}),
    ("Modern Physics", "Kenneth S. Krane",
     "3rd edition", "Wiley", 2012, "Modern physics", I, "physics", 50000,
     "Special relativity, the origins of quantum theory, atomic and nuclear structure, solid-state physics, "
     "particle physics and cosmology for second-year students."),
    ("Concepts of Modern Physics", "Arthur Beiser",
     "6th edition", "McGraw-Hill", 2003, "Modern physics", I, "physics,eng", 30000,
     "A compact introduction to relativity, quantum theory, atoms, molecules, statistical mechanics, solids "
     "and nuclei, widely used in first- and second-year courses."),
    ("Introduction to Solid State Physics", "Charles Kittel",
     "8th edition", "Wiley", 2005, "Condensed matter", A, "physics,eng", 65000,
     "Crystal structure, phonons, free-electron and band theory, semiconductors, superconductivity, magnetism "
     "and nanostructures."),
    ("Optics", "Eugene Hecht",
     "5th edition", "Pearson", 2016, "Optics", M, "physics,eng", 50000,
     "Waves, geometric optics, interference, diffraction, polarisation, Fourier optics, lasers and the basics "
     "of quantum optics."),
    ("Spacetime and Geometry", "Sean M. Carroll",
     "1st edition", "Addison-Wesley", 2004, "General relativity", A, "physics", 40000,
     "Special relativity, manifolds and curvature, Einstein's equations, black holes, gravitational waves and "
     "cosmology, for advanced undergraduates and graduate students.",
     {"subtitle": "An Introduction to General Relativity"}),
    ("Quantum Computation and Quantum Information", "Michael A. Nielsen, Isaac L. Chuang",
     "10th anniversary edition", "Cambridge University Press", 2010, "Quantum computing", A, "physics,cs", 40000,
     "The standard reference on quantum computing: qubits, quantum circuits, Shor's and Grover's algorithms, "
     "quantum noise, error correction and quantum information theory."),
])

ENGINEERING = _section("Engineering", [
    ("Engineering Mechanics: Statics", "Russell C. Hibbeler",
     "14th edition", "Pearson", 2015, "Mechanics", I, "eng", 55000,
     "Forces, equilibrium of particles and rigid bodies, structural analysis, friction, centroids and moments "
     "of inertia, with a careful problem-solving procedure.", F),
    ("Mechanics of Materials", "Russell C. Hibbeler",
     "10th edition", "Pearson", 2016, "Solid mechanics", M, "eng", 55000,
     "Stress, strain, axial load, torsion, bending, transverse shear, combined loading, deflection of beams "
     "and buckling of columns.", F),
    ("Fundamentals of Electric Circuits", "Charles K. Alexander, Matthew N. O. Sadiku",
     "6th edition", "McGraw-Hill", 2016, "Electrical circuits", I, "eng,cs", 60000,
     "DC and AC circuit analysis, operational amplifiers, first- and second-order circuits, frequency "
     "response, two-port networks, and Laplace and Fourier methods.", F),
    ("Thermodynamics: An Engineering Approach", "Yunus A. Çengel, Michael A. Boles, Mehmet Kanoğlu",
     "9th edition", "McGraw-Hill", 2018, "Thermodynamics", I, "eng", 65000,
     "Energy, properties of pure substances, the first and second laws, entropy, exergy, and power and "
     "refrigeration cycles, with engineering applications throughout.", F),
    ("Digital Design", "M. Morris Mano, Michael D. Ciletti",
     "6th edition", "Pearson", 2017, "Digital logic", I, "eng,cs", 50000,
     "Number systems, Boolean algebra, combinational and sequential logic, registers, memory, and an "
     "introduction to Verilog, VHDL and SystemVerilog.", F),
    ("Signals and Systems", "Alan V. Oppenheim, Alan S. Willsky, S. Hamid Nawab",
     "2nd edition", "Prentice Hall", 1996, "Signals and systems", M, "eng", 55000,
     "Continuous and discrete-time signals, linear time-invariant systems, Fourier series and transforms, "
     "sampling, and Laplace and z-transforms.", F),
    ("Microelectronic Circuits", "Adel S. Sedra, Kenneth C. Smith, Tony Chan Carusone, Vincent Gaudet",
     "8th edition", "Oxford University Press", 2019, "Electronics", M, "eng", 75000,
     "Diodes, MOSFETs and BJTs, amplifier design, frequency response, feedback, operational amplifiers and "
     "digital CMOS circuits.", F),
    ("Materials Science and Engineering: An Introduction", "William D. Callister Jr., David G. Rethwisch",
     "10th edition", "Wiley", 2018, "Materials", I, "eng,physics", 55000,
     "Atomic structure, crystal defects, diffusion, mechanical properties, phase diagrams, metals, ceramics, "
     "polymers and composites, and their electrical and thermal behaviour.", F),
    ("Engineering Mechanics: Dynamics", "Russell C. Hibbeler",
     "14th edition", "Pearson", 2015, "Mechanics", I, "eng,physics", 55000,
     "Kinematics and kinetics of particles and rigid bodies, work and energy, impulse and momentum, and "
     "vibrations."),
    ("Vector Mechanics for Engineers: Statics and Dynamics",
     "Ferdinand P. Beer, E. Russell Johnston Jr., David F. Mazurek, Phillip J. Cornwell, Brian P. Self",
     "12th edition", "McGraw-Hill", 2018, "Mechanics", I, "eng", 70000,
     "The long-established statics and dynamics text that uses vector methods throughout, with many sample "
     "problems."),
    ("The Art of Electronics", "Paul Horowitz, Winfield Hill",
     "3rd edition", "Cambridge University Press", 2015, "Electronics", M, "eng,physics", 65000,
     "A practical, design-oriented guide to analogue and digital electronics, full of real circuits, rules of "
     "thumb and lessons from experience.", {"pdf": False}),
    ("Discrete-Time Signal Processing", "Alan V. Oppenheim, Ronald W. Schafer",
     "3rd edition", "Pearson", 2009, "Signal processing", A, "eng", 65000,
     "Sampling, the z-transform, filter design, the discrete Fourier transform, FFT algorithms and spectral "
     "analysis."),
    ("Modern Control Engineering", "Katsuhiko Ogata",
     "5th edition", "Prentice Hall", 2009, "Control systems", M, "eng", 55000,
     "Modelling of dynamic systems, transient and steady-state response, root locus, frequency response, PID "
     "control and state-space design, with MATLAB examples."),
    ("Fluid Mechanics", "Frank M. White",
     "8th edition", "McGraw-Hill", 2015, "Fluid mechanics", M, "eng", 55000,
     "Fluid statics, integral and differential relations, dimensional analysis, pipe flow, boundary layers, "
     "potential flow, compressible flow and turbomachinery."),
    ("Fundamentals of Heat and Mass Transfer",
     "Theodore L. Bergman, Adrienne S. Lavine, Frank P. Incropera, David P. DeWitt",
     "8th edition", "Wiley", 2017, "Heat transfer", M, "eng", 65000,
     "Conduction, convection, radiation, heat exchangers and mass transfer, with a systematic method for "
     "solving engineering problems."),
    ("Shigley's Mechanical Engineering Design", "Richard G. Budynas, J. Keith Nisbett",
     "11th edition", "McGraw-Hill", 2019, "Machine design", A, "eng", 70000,
     "Design of machine elements: failure theories, fatigue, shafts, bearings, gears, springs, fasteners and "
     "welded joints."),
    ("Engineering Electromagnetics", "William H. Hayt, John A. Buck",
     "9th edition", "McGraw-Hill", 2018, "Electromagnetism", M, "eng", 55000,
     "Vector analysis, electrostatics, magnetostatics, Maxwell's equations, transmission lines, plane waves "
     "and waveguides for electrical engineering students."),
    ("Structural Analysis", "Russell C. Hibbeler",
     "10th edition", "Pearson", 2017, "Structural engineering", M, "eng", 55000,
     "Analysis of trusses, beams and frames, influence lines, deflections, and the force and displacement "
     "methods, including matrix analysis."),
    ("Communication Systems", "Simon Haykin, Michael Moher",
     "5th edition", "Wiley", 2009, "Communications", M, "eng", 50000,
     "Amplitude and angle modulation, sampling, pulse modulation, noise, digital baseband and passband "
     "transmission, and information theory."),
])

CHEMISTRY_BIOLOGY = _section("Chemistry & Biology", [
    ("Chemistry: The Central Science",
     "Theodore L. Brown, H. Eugene LeMay, Bruce E. Bursten, Catherine J. Murphy, Patrick M. Woodward, "
     "Matthew W. Stoltzfus",
     "14th edition", "Pearson", 2017, "General chemistry", I, "eng", 65000,
     "A complete general chemistry course: atoms, bonding, reactions, thermochemistry, gases, equilibrium, "
     "acids and bases, electrochemistry and nuclear chemistry.", F),
    ("Campbell Biology",
     "Lisa A. Urry, Michael L. Cain, Steven A. Wasserman, Peter V. Minorsky, Rebecca B. Orr",
     "12th edition", "Pearson", 2020, "Biology", I, "", 75000,
     "The standard introductory biology text: the chemistry of life, the cell, genetics, evolution, the "
     "diversity of life, plant and animal form and function, and ecology.", F),
    ("Organic Chemistry", "Jonathan Clayden, Nick Greeves, Stuart Warren",
     "2nd edition", "Oxford University Press", 2012, "Organic chemistry", M, "", 35000,
     "Explains organic chemistry through mechanisms and structure rather than memorisation, from carbonyl "
     "chemistry to stereochemistry and synthesis."),
    ("Atkins' Physical Chemistry", "Peter Atkins, Julio de Paula, James Keeler",
     "11th edition", "Oxford University Press", 2018, "Physical chemistry", M, "physics", 50000,
     "Thermodynamics, kinetics, quantum chemistry, spectroscopy and statistical thermodynamics, with the "
     "mathematical background built in."),
    ("Molecular Biology of the Cell",
     "Bruce Alberts, Alexander Johnson, Julian Lewis, David Morgan, Martin Raff, Keith Roberts, Peter Walter",
     "6th edition", "Garland Science", 2014, "Cell biology", A, "", 75000,
     "The authoritative reference on how cells work: DNA and genomes, gene expression, membranes, cell "
     "signalling, the cytoskeleton, the cell cycle and cancer."),
    ("Lehninger Principles of Biochemistry", "David L. Nelson, Michael M. Cox",
     "7th edition", "W. H. Freeman", 2017, "Biochemistry", M, "", 65000,
     "Biomolecules, enzymes, metabolism and its regulation, and the flow of genetic information, with an "
     "emphasis on core principles."),
])

NON_FICTION = _section("Non-fiction", [
    ("A Brief History of Time", "Stephen Hawking",
     "1st edition", "Bantam Books", 1988, "Cosmology", G, "physics", 15000,
     "Hawking's account of the universe for general readers: the big bang, black holes, the nature of time "
     "and the search for a unified theory.", F),
    ("Gödel, Escher, Bach", "Douglas R. Hofstadter",
     "1st edition", "Basic Books", 1979, "Mathematics and mind", G, "cs,math", 15000,
     "Weaves together Gödel's incompleteness theorem, Escher's art and Bach's music to explore "
     "self-reference, formal systems and how minds might arise from them.",
     {**F, "subtitle": "An Eternal Golden Braid"}),
    ("The Code Book", "Simon Singh",
     "1st edition", "Fourth Estate", 1999, "Cryptography", G, "cs", 15000,
     "The history of secret writing, from ancient ciphers and the Enigma machine to public-key cryptography "
     "and quantum cryptography.", F),
    ("\"Surely You're Joking, Mr. Feynman!\"", "Richard P. Feynman, Ralph Leighton",
     "1st edition", "W. W. Norton", 1985, "Memoir", G, "physics", 15000,
     "Feynman's stories of safecracking at Los Alamos, playing bongo drums, learning to draw and doing "
     "physics, told with his trademark curiosity.", F),
    ("The Man Who Knew Infinity", "Robert Kanigel",
     "1st edition", "Scribner", 1991, "Biography", G, "math", 15000,
     "The life of Srinivasa Ramanujan, the self-taught Indian mathematician, and his collaboration with "
     "G. H. Hardy at Cambridge.", F),
    ("The Innovators", "Walter Isaacson",
     "1st edition", "Simon & Schuster", 2014, "History of computing", G, "cs", 15000,
     "How the computer and the internet were created by collaborating teams, from Ada Lovelace and Alan "
     "Turing to the pioneers of the personal computer and the web.", F),
    ("Cosmos", "Carl Sagan",
     "1st edition", "Random House", 1980, "Astronomy", G, "physics", 15000,
     "Sagan's tour of the universe and of how science came to understand it, written alongside his "
     "television series."),
    ("The Selfish Gene", "Richard Dawkins",
     "1st edition", "Oxford University Press", 1976, "Evolution", G, "", 15000,
     "Explains evolution from the gene's point of view, and introduced the idea of the meme."),
    ("Fermat's Last Theorem", "Simon Singh",
     "1st edition", "Fourth Estate", 1997, "Mathematics", G, "math", 15000,
     "The story of the 350-year search for a proof of Fermat's famous claim, ending with Andrew Wiles's "
     "proof in the 1990s."),
    ("The Elegant Universe", "Brian Greene",
     "1st edition", "W. W. Norton", 1999, "Physics", G, "physics", 15000,
     "An accessible introduction to relativity, quantum mechanics and string theory, and the attempt to "
     "reconcile them."),
    ("The Making of the Atomic Bomb", "Richard Rhodes",
     "1st edition", "Simon & Schuster", 1986, "History of science", G, "physics", 15000,
     "The history of nuclear physics and the Manhattan Project, from the discovery of the nucleus to "
     "Hiroshima."),
    ("The Structure of Scientific Revolutions", "Thomas S. Kuhn",
     "1st edition", "University of Chicago Press", 1962, "Philosophy of science", G, "", 15000,
     "Kuhn's influential argument that science advances through paradigm shifts rather than steady "
     "accumulation."),
    ("The Joy of x", "Steven Strogatz",
     "1st edition", "Houghton Mifflin Harcourt", 2012, "Mathematics", G, "math", 15000,
     "Short, lively essays on the ideas behind numbers, algebra, geometry, calculus, statistics and infinity.",
     {"subtitle": "A Guided Tour of Math, from One to Infinity"}),
    ("Weapons of Math Destruction", "Cathy O'Neil",
     "1st edition", "Crown", 2016, "Technology and society", G, "cs,math", 15000,
     "How opaque, unaccountable algorithms used in hiring, lending, policing and education can reinforce "
     "inequality."),
    ("Hackers: Heroes of the Computer Revolution", "Steven Levy",
     "1st edition", "Anchor Press/Doubleday", 1984, "History of computing", G, "cs", 15000,
     "The story of the programmers who shaped early computing culture, from MIT's model railroad club to the "
     "first personal computers and games."),
    ("The Gene: An Intimate History", "Siddhartha Mukherjee",
     "1st edition", "Scribner", 2016, "Genetics", G, "", 15000,
     "The history of genetics from Mendel and Darwin to genome editing, interwoven with the author's family "
     "history."),
    ("Sapiens: A Brief History of Humankind", "Yuval Noah Harari",
     "1st English edition", "Harvill Secker", 2014, "History", G, "", 15000,
     "A sweeping history of the human species, from the cognitive revolution through agriculture and empire "
     "to science and capitalism."),
    ("Thinking, Fast and Slow", "Daniel Kahneman",
     "1st edition", "Farrar, Straus and Giroux", 2011, "Psychology", G, "", 15000,
     "A Nobel laureate explains the two systems of thinking, fast intuition and slow deliberation, and the "
     "biases that shape our judgements."),
    ("Astrophysics for People in a Hurry", "Neil deGrasse Tyson",
     "1st edition", "W. W. Norton", 2017, "Astronomy", G, "physics", 15000,
     "Short chapters on the big ideas of modern astrophysics, from the big bang and dark matter to "
     "exoplanets."),
])

FICTION = _section("Fiction", [
    ("Project Hail Mary", "Andy Weir",
     "1st edition", "Ballantine Books", 2021, "Science fiction", G, "", 15000,
     "A science teacher wakes alone on a spaceship with no memory of how he got there, and has to use "
     "science to save Earth.", F),
    ("Dune", "Frank Herbert",
     "1st edition", "Chilton Books", 1965, "Science fiction", G, "", 15000,
     "On the desert planet Arrakis, young Paul Atreides is drawn into a struggle over the most valuable "
     "substance in the universe.", F),
    ("Foundation", "Isaac Asimov",
     "1st edition", "Gnome Press", 1951, "Science fiction", G, "", 15000,
     "As the Galactic Empire declines, the mathematician Hari Seldon uses psychohistory to shorten the dark "
     "age that will follow.", F),
    ("The Three-Body Problem", "Cixin Liu",
     "English translation by Ken Liu", "Tor Books", 2014, "Science fiction", G, "", 15000,
     "During China's Cultural Revolution, a secret military project makes contact with an alien "
     "civilisation, with consequences that reach the present day.", F),
    ("The Martian", "Andy Weir",
     "1st edition", "Crown", 2014, "Science fiction", G, "eng", 15000,
     "Stranded on Mars after his crew leaves him for dead, botanist and engineer Mark Watney relies on "
     "engineering, chemistry and stubbornness to survive until rescue."),
    ("Flatland", "Edwin A. Abbott",
     "Dover Thrift edition", "Dover Publications", 1992, "Mathematical fiction", G, "math", 15000,
     "A square living in a two-dimensional world encounters the third dimension: a Victorian satire, first "
     "published in 1884, that is also a playful lesson in thinking about dimensions.",
     {"subtitle": "A Romance of Many Dimensions"}),
    ("Frankenstein", "Mary Shelley",
     "Penguin Classics edition", "Penguin Classics", 2003, "Gothic fiction", G, "", 15000,
     "Victor Frankenstein creates life and then abandons it: the 1818 novel often called the first science "
     "fiction story."),
    ("Neuromancer", "William Gibson",
     "1st edition", "Ace Books", 1984, "Cyberpunk", G, "cs", 15000,
     "A washed-up hacker is hired for one last job in the novel that defined cyberpunk and popularised the "
     "word cyberspace.", {"stock": 0}),
])

BOOKS = COMPUTER_SCIENCE + MATHEMATICS + PHYSICS + ENGINEERING + CHEMISTRY_BIOLOGY + NON_FICTION + FICTION
