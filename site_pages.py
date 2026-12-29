"""Words for the About Us, Admissions and Contact pages.

Facts come from online.reva.edu.in and are listed in docs/admissions/claims-register.md.
build.py supplies the shared pieces and lays the pages out. Fees, durations and
eligibility are never written here: build.py takes them from PROGRAMMES.
"""

# The vision, the mission and both leadership messages are quoted exactly as REVA publishes them.
VISION = ("To be a globally recognised leader in technology-driven online education that empowers "
          "students to achieve excellence and the well-being of all.")
MISSION = [
    ("Empowering every learner",
     "To make education accessible and meaningful for every student. Through technology & flexible learning, "
     "we help students across the Globe achieve their goals and make a positive impact on society."),
    ("Limitless learning",
     "To remove barriers to education by offering flexible and technology-driven learning experiences "
     "that are accessible to all."),
    ("Student-centric",
     "To deliver high-quality online learning with cutting-edge technology, with a student-centric approach."),
]
PHILOSOPHY = "Innovation, integrity, excellence, and learner first education."

LEADERS = [
    dict(name="Dr. P. Shyama Raju", role="Founder and Chancellor, REVA University",
         img="chancellor-shyama-raju.webp",
         quote="I have often heard from my students that when they complete their education at REVA University, "
               "they always want to come back. REVA is a second home to them, and they wish to continue their "
               "learning journey even after they complete their degrees. This heartfelt sentiment sparked a thought in "
               "my mind and ultimately gave way to the establishment of the Centre for Distance & Online Education "
               "for launching our Online Learning (OL)."),
    dict(name="Dr. M. Dhanamjaya", role="Registrar, REVA University",
         img="registrar-m-dhanamjaya.webp",
         quote="The Centre for Distance and Online Education (CDOE) at REVA University is dedicated to providing "
               "flexible, high-quality education that enables learners to achieve their academic and professional "
               "goals from anywhere. Our online programmes are designed to cater to the needs of students, working professionals, and "
               "lifelong learners seeking to enhance their knowledge and advance their careers."),
]

STRENGTHS = [
    ("Industry-Aligned-Curriculum.svg", "Industry-relevant curriculum",
     "Built with industry partners to match real trends and produce job-ready graduates."),
    ("Expert-Faculty.svg", "Expert faculty",
     "Senior academicians and industry professionals offer mentorship rooted in real-world experience."),
    ("Verification.svg", "Recognised degrees",
     "UGC-entitled online degrees carry the same academic weight as on-campus programmes and are recognised across industries."),
]
LEARNING = [
    ("Live classes", "Real-time interactive sessions with faculty and peers."),
    ("Recorded lectures", "Revise at any time and learn at your own pace."),
    ("Dedicated LMS", "Course material and progress in one place."),
    ("Mentorship", "Continuous guidance from advisors throughout the programme."),
    ("Peer learning", "Discussion forums and a connected learner community."),
    ("Flexibility", "Balance education with work, family and life."),
]
RECOGNITION = [
    ("UGC", "UGC-entitled", "REVA University is entitled by the University Grants Commission (UGC) to offer online degrees."),
    ("A+", "NAAC grade", "Accredited with an A+ grade by NAAC, reflecting the university's commitment to quality education and academic excellence."),
    ("20+", "Years of legacy", "Two decades of academic rigour support the university's online programmes."),
]

ADMISSION_STEPS = [
    ("Counselling", "Counselling", "Discuss programmes, fees and eligibility with a counsellor."),
    ("Registration", "Registration", "Complete the online registration form. A registration fee applies."),
    ("Upload", "Upload documents", "Submit your academic transcripts and government ID."),
    ("Verification", "Document verification", "Your submitted documents are reviewed and verified."),
    ("Fee-Payment", "Fee payment", "Pay the programme fee by term or through an EMI plan."),
    ("Enrolment", "Enrolment and LMS access", "Access the learning management system (LMS) and commence your classes."),
]
DOCUMENTS = [
    ("Government ID", "Aadhaar, passport or any other valid photo ID."),
    ("Academic transcripts", "Class 10, Class 12 and bachelor's degree mark sheets, where applicable."),
    ("Photograph", "A recent passport-size photograph."),
    ("Passport copy", "Required for international and NRI applicants only."),
]
PAYMENT = [
    ("0% EMI for 12 months", "Available through the university's NBFC financing partners."),
    ("Term-wise payment", "Pay the programme fee term by term as you progress through the programme."),
    ("Corporate sponsorship", "A letter of support and GST invoicing are provided for employer-funded learners."),
]
ADMISSIONS_FAQS = [
    ("How do I apply for admission?",
     "The entire admission process is completed online, from registration to enrolment. An admissions counsellor is available to guide you."),
    ("Which documents are required for admission?",
     "Applicants are generally required to submit academic mark sheets, a government ID, a passport-size photograph and any other documents the university requests."),
    ("Is there an entrance examination?",
     "Most programmes offer merit-based admission and do not require an entrance examination."),
    ("Is there an application fee?", "Yes. A registration fee applies at the time of application."),
    ("Can international learners apply?",
     "Yes. Eligible international and SAARC students are welcome to apply. A passport copy is required."),
    ("Are scholarships available?",
     "Scholarships may be available under eligible categories, as announced by the university."),
    ("Can the programme fee be paid in instalments?",
     "Yes. The fee can be paid term by term. EMI options and financial assistance may also be available through approved financing partners."),
    ("When is access to the LMS provided?",
     "Access to the learning management system (LMS) is provided after admission is confirmed and the fee is paid."),
]
CONTACT_FAQS = [
    ("How can I contact REVA University Online?",
     "You may contact the admissions team by phone, by email, on WhatsApp or through the enquiry form on this website."),
    ("Can I speak directly with an admissions counsellor?",
     "Yes. Admissions counsellors are available to assist prospective students with programmes, eligibility, fees and the admission process."),
    ("Can I request a callback?",
     "Yes. Submit the enquiry form with your name and mobile number to request a call from an admissions counsellor."),
    ("When can I expect a response?",
     "The admissions team replies within 24 hours. Most enquiries are addressed within standard working hours."),
    ("Where is the university located?",
     "REVA University is located at Rukmini Knowledge Park, Kattigenahalli, Yelahanka, Bangalore, Karnataka, India, 560 064."),
]
MAP_URL = "https://maps.app.goo.gl/N1P66WpD3BJHEvU16"
