import streamlit as st
from PIL import Image
from backend import analyze_student_content

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="KindAI — Safe & Responsible Digital Communication",
    page_icon="🛡️",
    layout="wide",
)

# --- CUSTOM STYLING ---
st.markdown(
    """
    <style>
    .hero-box {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 55%, #0d9488 100%);
        padding: 24px 28px;
        border-radius: 16px;
        color: white;
        margin-bottom: 20px;
    }
    .hero-box h1 { margin: 0; font-size: 2rem; font-weight: 800; }
    .hero-box p { margin: 6px 0 0 0; opacity: 0.92; font-size: 1rem; }
    .rewrite-box {
        background-color: #ecfdf5;
        border-left: 5px solid #10b981;
        padding: 14px 16px;
        border-radius: 8px;
        color: #065f46;
        font-weight: 600;
        margin: 8px 0;
    }
    .safeguard-banner {
        background-color: #f1f5f9;
        border-left: 4px solid #0f766e;
        padding: 12px 14px;
        border-radius: 8px;
        font-size: 0.88rem;
        color: #334155;
        margin-top: 16px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- HERO HEADER ---
st.markdown(
    """
    <div class="hero-box">
        <h1>🛡️ KindAI</h1>
        <p>Generative AI Assistant for Safe, Empathetic & Responsible Student Communication</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SIDEBAR: API KEY & RESPONSIBLE AI STATUS ---
with st.sidebar:
    st.header("⚙️ KindAI Configuration")
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="Paste your Gemini API key...",
        help="Your key stays in your current browser session and is never stored on disk.",
    )
    if api_key.strip():
        st.success("Live Gemini Engine Connected ✓")
    else:
        st.warning("Enter your Gemini API key above to run live analysis.")

    st.divider()
    st.subheader("🛡️ Active AI Safeguards")
    st.markdown(
        """
        - **Hate Speech Filter:** `BLOCK_LOW_AND_ABOVE`
        - **Harassment Filter:** `BLOCK_LOW_AND_ABOVE`
        - **Structured Schema:** Pydantic `SafetyReport`
        - **Tone Calibration:** Age-appropriate peer mentor
        """
    )

# --- MAIN NAVIGATION TABS ---
tab_guard, tab_hub, tab_quiz = st.tabs(
    [
        "💬 Message & Meme Guard",
        "🌍 Digital Citizenship Hub",
        "🏆 Digital Citizen Quiz",
    ]
)

# ==============================================================================
# TAB 1: MESSAGE & MEME GUARD
# ==============================================================================
with tab_guard:
    col_in, col_out = st.columns([1.05, 0.95], gap="large")

    with col_in:
        st.subheader("Check a Message or Post Before Sending")
        st.caption(
            "Test how KindAI detects cyberbullying, misinformation, or emotional distress and suggests kind alternatives."
        )

        # Quick Demo Preset Buttons
        if "draft_msg" not in st.session_state:
            st.session_state.draft_msg = ""

        st.markdown("**Quick Demo Scenarios:**")
        p1, p2, p3, p4 = st.columns(4)
        if p1.button("😠 Harsh Chat", use_container_width=True):
            st.session_state.draft_msg = (
                "Nobody wants you on our science project team, your ideas are always super dumb."
            )
        if p2.button("📢 Fake Rumor", use_container_width=True):
            st.session_state.draft_msg = (
                "BREAKING: Tomorrow's school exam got cancelled! Forward this to every class group right now!"
            )
        if p3.button("😔 Stressed Peer", use_container_width=True):
            st.session_state.draft_msg = (
                "I failed my math test again and everyone laughed. Honestly I feel like giving up."
            )
        if p4.button("🌟 Kind Note", use_container_width=True):
            st.session_state.draft_msg = (
                "Hey! Great job presenting your model today—I really liked how clearly you explained it."
            )

        user_message = st.text_area(
            "Student Message, Comment, or Caption:",
            value=st.session_state.draft_msg,
            height=130,
            placeholder="Type or paste a message here...",
        )

        uploaded_file = st.file_uploader(
            "Optional: Upload a meme or chat screenshot (PNG/JPG)",
            type=["png", "jpg", "jpeg", "webp"],
        )
        pil_img = None
        if uploaded_file is not None:
            pil_img = Image.open(uploaded_file)
            st.image(pil_img, caption="Uploaded Image Preview", width=260)

        analyze_clicked = st.button(
            "✨ Analyze & Protect with KindAI",
            type="primary",
            use_container_width=True,
        )

    with col_out:
        st.subheader("KindAI Safety & Empathy Report")
        st.caption("Real-time multimodal analysis powered by Google Gemini & Pydantic.")

        if analyze_clicked:
            with st.spinner("Analyzing tone, facts, and emotional cues..."):
                try:
                    report, model_used = analyze_student_content(
                        api_key=api_key,
                        message_text=user_message,
                        uploaded_image=pil_img,
                    )

                    if report.status == "Safe":
                        st.success(f"**{report.status}** • {report.category}")
                    elif report.status == "Caution":
                        st.warning(f"**{report.status}** • {report.category}")
                    else:
                        st.error(f"**{report.status}** • {report.category}")

                    st.markdown("**Why KindAI Flagged This:**")
                    st.write(report.explanation)

                    st.markdown("**✨ Constructive / Uplifting Response:**")
                    st.markdown(
                        f'<div class="rewrite-box">"{report.rewrite}"</div>',
                        unsafe_allow_html=True,
                    )

                    st.markdown("**💡 Digital Citizenship Takeaway:**")
                    st.info(report.tip)
                    st.caption(f"Engine: `{model_used}` • Schema validated via Pydantic")

                except Exception as exc:
                    st.error(f"Could not complete analysis: {exc}")
        else:
            st.info(
                "Enter a message or click a **Quick Demo Scenario** on the left, then click **Analyze & Protect with KindAI**."
            )

        st.markdown(
            """
            <div class="safeguard-banner">
                <strong>🛡️ Responsible AI Safeguard Active:</strong> Multi-layer safety filters block hate speech, harassment, and harmful advice while keeping feedback constructive for students.
            </div>
            """,
            unsafe_allow_html=True,
        )

# ==============================================================================
# TAB 2: DIGITAL CITIZENSHIP HUB
# ==============================================================================
with tab_hub:
    st.subheader("🌍 Student Digital Citizenship Guide")
    st.write(
        "Explore the four core pillars of safe, kind, and responsible online behavior—then test your knowledge in the **Digital Citizen Quiz** tab!"
    )

    pillars = {
        "🤝 1. Digital Empathy": {
            "summary": "When we text or comment, we cannot see facial expressions or tone of voice. Practicing digital empathy means pausing to ask: 'How would I feel if someone sent this to me?'",
            "scenario": "A classmate posts a drawing they worked hard on, and someone comments 'Looks like a 5-year-old drew this.'",
            "dos": [
                "Follow the THINK rule before posting: True, Helpful, Inspiring, Necessary, and Kind.",
                "Give specific, encouraging feedback when peers share creative work.",
                "Resolve misunderstandings calmly in person rather than angry group chats.",
            ],
            "donts": [
                "Don't post mean jokes just to get laughs or likes in a group chat.",
                "Don't intentionally exclude classmates from study groups.",
                "Don't reply while angry—take a 5-minute cooldown first.",
            ],
        },
        "🔍 2. Fact-Checking & Truth": {
            "summary": "False rumors, edited screenshots, and AI deepfakes spread rapidly in student chats. Good digital citizens verify claims before hitting Forward.",
            "scenario": "A forwarded screenshot claims school is closed tomorrow, even though no official school notice was sent.",
            "dos": [
                "Verify news with official school notices, teachers, or two trusted sources.",
                "Inspect viral screenshots for missing dates, blurry fonts, or odd details.",
                "Politely inform friends when a viral rumor turns out to be false.",
            ],
            "donts": [
                "Don't trust a message just because it says 'URGENT' or 'Forwarded many times'.",
                "Don't spread unverified gossip about classmates or teachers.",
                "Don't share sensational headlines without checking facts.",
            ],
        },
        "🔒 3. Privacy & Footprints": {
            "summary": "Everything you post, like, or share creates a lasting trail called your Digital Footprint. Protecting your privacy keeps you safe from scammers and future regret.",
            "scenario": "Posting a public photo in uniform that clearly shows your school ID badge or home address.",
            "dos": [
                "Keep social profiles private and use strong, unique passwords.",
                "Ask permission before posting photos or videos of friends.",
                "Share hobbies, projects, and positive achievements.",
            ],
            "donts": [
                "Never post your phone number, home address, school ID, or OTPs.",
                "Don't assume disappearing messages cannot be screenshotted.",
                "Don't click suspicious links offering free game rewards.",
            ],
        },
        "🦸 4. Being an Upstander": {
            "summary": "Cyberbullying thrives when onlookers stay silent. An Upstander takes safe, positive action to support the target and stop the harm.",
            "scenario": "A new student is mocked in a class group chat.",
            "dos": [
                "Send a private supportive message to the targeted classmate.",
                "Calmly redirect the group chat ('Hey, let's keep this respectful').",
                "Save screenshots and report severe bullying or distress to a trusted adult.",
            ],
            "donts": [
                "Don't pile on with laughing emojis or forward hurtful memes.",
                "Don't attack the bully back with insults—it escalates harm.",
                "Don't keep serious threats or self-harm signs secret from adults.",
            ],
        },
    }

    selected_pillar = st.radio(
        "Select a Digital Citizenship Pillar:",
        list(pillars.keys()),
        horizontal=True,
    )

    p_data = pillars[selected_pillar]
    st.markdown(f"### {selected_pillar}")
    st.write(p_data["summary"])
    st.info(f"**📌 Real School Scenario:** {p_data['scenario']}")

    c_do, c_dont = st.columns(2)
    with c_do:
        st.success("**✅ Good Digital Citizen Habits**")
        for item in p_data["dos"]:
            st.markdown(f"- {item}")
    with c_dont:
        st.error("**❌ Habits to Avoid**")
        for item in p_data["donts"]:
            st.markdown(f"- {item}")

# ==============================================================================
# TAB 3: INTERACTIVE DIGITAL CITIZEN QUIZ
# ==============================================================================
with tab_quiz:
    st.subheader("🏆 Digital Citizenship Challenge Quiz")
    st.caption("Answer 5 real-world student scenarios to earn your KindAI Digital Guardian badge.")

    quiz_questions = [
        {
            "q": "1. Someone shares an embarrassing photo of a classmate in your group chat and others send laughing emojis. What is the best Upstander move?",
            "options": [
                "Forward it to another group so more people see it",
                "Message your classmate privately to support them, calmly discourage sharing, and report if needed",
                "Stay completely silent and ignore it",
                "Reply with insults toward the person who posted it",
            ],
            "answer_idx": 1,
            "explanation": "Supporting the target privately and calmly discouraging further sharing stops bullying without escalating hostility.",
        },
        {
            "q": "2. You get a forwarded message: 'URGENT! Exams cancelled tomorrow—forward to 10 friends!' What should you do first?",
            "options": [
                "Immediately forward it to every class group",
                "Post it on your social story",
                "Check official school notices or ask a teacher before sharing",
                "Believe it because it says URGENT",
            ],
            "answer_idx": 2,
            "explanation": "Urgent forwards are classic misinformation traps. Always verify via official school channels.",
        },
        {
            "q": "3. Which detail is SAFE to share in a public student bio?",
            "options": [
                "Your home street address and phone number",
                "Your interest in coding, sports, and science projects",
                "A close-up photo of your school ID card",
                "Your daily schedule when nobody is home",
            ],
            "answer_idx": 1,
            "explanation": "Sharing positive hobbies builds a great digital footprint while keeping private location and ID details safe.",
        },
        {
            "q": "4. A friend texts: 'I messed up my presentation today, I feel so useless.' How should you reply?",
            "options": [
                "Reply 'Haha yeah that was rough'",
                "Ignore their message for days",
                "Show empathy: remind them one mistake doesn't define them and offer to listen or practice together",
                "Screenshot their text and share it in a group",
            ],
            "answer_idx": 2,
            "explanation": "Empathetic, supportive responses help distressed peers feel valued and encouraged.",
        },
        {
            "q": "5. What does the 'N' stand for in the THINK rule before posting online?",
            "options": ["Noisy", "Necessary", "Negative", "Newsworthy"],
            "answer_idx": 1,
            "explanation": "THINK stands for: Is it True, Helpful, Inspiring, Necessary, and Kind?",
        },
    ]

    user_answers = []
    for idx, item in enumerate(quiz_questions):
        st.markdown(f"**{item['q']}**")
        choice = st.radio(
            f"Choose an option for Question {idx + 1}:",
            item["options"],
            index=None,
            key=f"q_{idx}",
            label_visibility="collapsed",
        )
        user_answers.append(choice)
        st.write("")

    if st.button("🏅 Submit Quiz & Check My Badge", type="primary"):
        if None in user_answers:
            st.warning("Please answer all 5 questions before submitting!")
        else:
            score = 0
            st.divider()
            for idx, item in enumerate(quiz_questions):
                correct_text = item["options"][item["answer_idx"]]
                if user_answers[idx] == correct_text:
                    score += 1
                    st.success(f"**Q{idx + 1} Correct!** {item['explanation']}")
                else:
                    st.error(
                        f"**Q{idx + 1} Incorrect.** Correct answer: *{correct_text}*. — {item['explanation']}"
                    )

            st.divider()
            if score >= 4:
                st.balloons()
                st.success(
                    f"🌟 **Certified KindAI Digital Guardian!** You scored **{score} / {len(quiz_questions)}**."
                )
            else:
                st.info(
                    f"🛡️ **Rising Digital Citizen!** You scored **{score} / {len(quiz_questions)}**. Review the Digital Citizenship Hub and try again!"
                )