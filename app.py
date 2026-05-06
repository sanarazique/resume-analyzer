import streamlit as st
import sqlite3
import hashlib
import PyPDF2
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt

# ---------------- CSS (UI + Animation) ----------------
st.markdown("""
<style>

/* 🌌 GLOBAL APP BACKGROUND (ALWAYS DARK) */
.stApp {
    background: linear-gradient(135deg, #020617, #0b1b3a);
    color: white;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #0a0f1f;
}

/* Card */
.box {
    background-color: rgba(255,255,255,0.08);
    backdrop-filter: blur(10px);
    padding: 30px;
    border-radius: 15px;
    box-shadow: 0px 10px 25px rgba(0,0,0,0.4);
    animation: fadeIn 1s ease-in-out;
    color: white;
}

/* Animation */
@keyframes fadeIn {
    from {opacity: 0; transform: translateY(30px);}
    to {opacity: 1; transform: translateY(0);}
}

/* Buttons */
div.stButton > button {
    background-color: #1e3a8a;
    color: white;
    border-radius: 10px;
    transition: 0.3s;
    border: none;
}

div.stButton > button:hover {
    transform: scale(1.05);
    background-color: #2563eb;
}

/* Inputs */
input, textarea {
    background-color: #0f172a !important;
    color: white !important;
    border-radius: 8px;
}

/* Text */
h1, h2, h3, p {
    color: white !important;
}

</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
menu = ["Login", "Signup"]
choice = st.sidebar.selectbox("Menu", menu)

# 🌙 Dark Mode
dark_mode = st.sidebar.toggle("🌙 Dark Mode")

if dark_mode:
    st.markdown("""
    <style>
    [data-testid="stAppViewContainer"] {
        background: #0e1117;
        color: white;
    }

    .box {
        background-color: #1e1e1e;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

# ---------------- DATABASE ----------------
conn = sqlite3.connect('users.db')
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS users(
    username TEXT,
    password TEXT
)
''')
conn.commit()

# ---------------- HASH FUNCTION ----------------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ---------------- SESSION ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------------- SIGNUP ----------------
if choice == "Signup":

    col1, col2, col3 = st.columns([1,2,1])

    with col2:
        st.markdown('<div class="box">', unsafe_allow_html=True)

        st.markdown("## 📝 Create Account")

        new_user = st.text_input("👤 Username")
        new_pass = st.text_input("🔒 Password", type="password")

        if st.button("🚀 Signup"):
            hashed_pass = hash_password(new_pass)
            c.execute("INSERT INTO users VALUES (?, ?)", (new_user, hashed_pass))
            conn.commit()
            st.success("Account created successfully!")

        st.markdown('</div>', unsafe_allow_html=True)

# ---------------- LOGIN ----------------
elif choice == "Login":

    col1, col2, col3 = st.columns([1,2,1])

    with col2:
        st.markdown('<div class="box">', unsafe_allow_html=True)

        st.markdown("<h2 style='text-align:center;'>🔐 Welcome Back</h2>", unsafe_allow_html=True)

        username = st.text_input("👤 Username")
        password = st.text_input("🔒 Password", type="password")

        if st.button("🚀 Login"):
            hashed_pass = hash_password(password)
            c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, hashed_pass))
            data = c.fetchone()

            if data:
                st.session_state.logged_in = True
                st.balloons()
                st.success("Login Successful!")
                st.rerun()
            else:
                st.error("Invalid credentials")

        st.markdown('</div>', unsafe_allow_html=True)

# ---------------- MAIN APP ----------------
if st.session_state.logged_in:

    st.title("📄 AI Resume Analyzer")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    uploaded_file = st.file_uploader("📤 Upload Resume (PDF)", type="pdf")
    job_description = st.text_area("📝 Paste Job Description")

    skills_list = [
        "python", "java", "sql", "machine learning", "ai",
        "data science", "html", "css", "javascript",
        "deep learning", "aws", "docker"
    ]

    if uploaded_file is not None:
        with st.spinner("Analyzing your resume... ⏳"):

            pdf_reader = PyPDF2.PdfReader(uploaded_file)
            resume_text = ""

            for page in pdf_reader.pages:
                if page.extract_text():
                    resume_text += page.extract_text()

            st.subheader("📄 Resume Text")
            st.write(resume_text)

            resume_text_lower = resume_text.lower()
            found_skills = [skill for skill in skills_list if skill in resume_text_lower]

            st.subheader("💡 Detected Skills")
            for skill in found_skills:
                st.success(skill)

            if job_description:

                corpus = [resume_text, job_description]

                tfidf = TfidfVectorizer()
                vectors = tfidf.fit_transform(corpus)

                similarity = cosine_similarity(vectors[0:1], vectors[1:2])
                match_score = round(similarity[0][0] * 100, 2)

                st.subheader("📊 Match Score")
                st.write(f"{match_score}%")

                # Graph
                labels = ['Match', 'Gap']
                values = [match_score, 100 - match_score]

                fig, ax = plt.subplots()
                ax.bar(labels, values)
                st.pyplot(fig)

                # Missing skills
                job_text_lower = job_description.lower()
                missing_skills = []

                for skill in skills_list:
                    if skill in job_text_lower and skill not in found_skills:
                        missing_skills.append(skill)

                st.subheader("📉 Missing Skills")
                if missing_skills:
                    for skill in missing_skills:
                        st.error(skill)
                else:
                    st.success("No missing skills!")

                st.subheader("💡 Suggestions")
                if missing_skills:
                    for skill in missing_skills:
                        st.write(f"👉 Add {skill}")
                else:
                    st.write("Your resume is well aligned with the job description")