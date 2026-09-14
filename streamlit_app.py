import streamlit as st
import pandas as pd
from groq import Groq
import graphviz
import plotly.express as px
from datetime import date
import os


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI&DS AI Classroom Platform",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 AI&DS AI Classroom Platform")


# ============================================================
# GROQ API
# ============================================================

try:
    api_key = st.secrets["GROQ_API_KEY"]

    client = Groq(
        api_key=api_key
    )

except Exception:
    st.error(
        "⚠️ GROQ_API_KEY is not configured. "
        "Please add it under Streamlit Secrets."
    )
    st.stop()


# ============================================================
# SIDEBAR MENU
# ============================================================

menu = st.sidebar.radio(
    "📚 Select Module",
    [
        "💬 AI Chatbot",
        "📋 Attendance Entry",
        "📊 Attendance Dashboard",
        "📈 ML Diagram Generator"
    ]
)


# ============================================================
# AI CHATBOT
# ============================================================

if menu == "💬 AI Chatbot":

    st.header("🤖 AI Tutor")

    st.caption(
        "Powered by Groq • Machine Learning & Artificial Intelligence Tutor"
    )

    # --------------------------------------------------------
    # INITIALIZE CHAT HISTORY
    # --------------------------------------------------------

    if "messages" not in st.session_state:
        st.session_state.messages = []

    # --------------------------------------------------------
    # CLEAR CHAT
    # --------------------------------------------------------

    if st.button("🗑️ Clear Chat"):

        st.session_state.messages = []

        st.rerun()

    # --------------------------------------------------------
    # DISPLAY CHAT HISTORY
    # --------------------------------------------------------

    for msg in st.session_state.messages:

        with st.chat_message(msg["role"]):

            st.write(
                msg["content"]
            )

    # --------------------------------------------------------
    # USER INPUT
    # --------------------------------------------------------

    prompt = st.chat_input(
        "Ask your Machine Learning question..."
    )

    if prompt:

        # ----------------------------------------------------
        # SAVE USER MESSAGE
        # ----------------------------------------------------

        st.session_state.messages.append(
            {
                "role": "user",
                "content": prompt
            }
        )

        # ----------------------------------------------------
        # DISPLAY USER MESSAGE
        # ----------------------------------------------------

        with st.chat_message("user"):

            st.write(prompt)

        # ----------------------------------------------------
        # GROQ REQUEST
        # ----------------------------------------------------

        try:

            with st.chat_message("assistant"):

                with st.spinner("🤔 AI Tutor is thinking..."):

                    response = client.chat.completions.create(

                        # CURRENT GROQ MODEL
                        model="openai/gpt-oss-20b",

                        messages=st.session_state.messages,

                        temperature=0.7,

                        max_tokens=1024
                    )

                    reply = response.choices[0].message.content

                    st.write(reply)

            # ------------------------------------------------
            # SAVE ASSISTANT RESPONSE
            # ------------------------------------------------

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": reply
                }
            )

        except Exception as e:

            st.error(
                f"⚠️ Groq API Error: {e}"
            )


# ============================================================
# ATTENDANCE ENTRY
# ============================================================

if menu == "📋 Attendance Entry":

    st.header("📋 Student Attendance")

    # --------------------------------------------------------
    # CHECK STUDENT FILE
    # --------------------------------------------------------

    if not os.path.exists("students.csv"):

        st.error(
            "❌ students.csv was not found."
        )

        st.info(
            "Please place students.csv in the same folder "
            "as streamlit_app.py."
        )

        st.stop()

    # --------------------------------------------------------
    # READ STUDENT DATA
    # --------------------------------------------------------

    df = pd.read_csv(
        "students.csv"
    )

    # --------------------------------------------------------
    # VALIDATE COLUMNS
    # --------------------------------------------------------

    required_columns = [
        "Register",
        "Name"
    ]

    for column in required_columns:

        if column not in df.columns:

            st.error(
                f"❌ Missing column: {column}"
            )

            st.stop()

    # --------------------------------------------------------
    # DATE
    # --------------------------------------------------------

    selected_date = st.date_input(
        "📅 Select Date",
        date.today()
    )

    st.subheader(
        f"Attendance — {selected_date}"
    )

    # --------------------------------------------------------
    # ATTENDANCE LIST
    # --------------------------------------------------------

    attendance_data = []

    for i, row in df.iterrows():

        status = st.selectbox(

            f"{row['Register']} — {row['Name']}",

            [
                "Present",
                "Absent"
            ],

            key=f"attendance_{row['Register']}_{selected_date}"
        )

        attendance_data.append(
            {
                "Register": row["Register"],
                "Name": row["Name"],
                "Status": status,
                "Date": str(selected_date)
            }
        )

    # --------------------------------------------------------
    # SAVE ATTENDANCE
    # --------------------------------------------------------

    if st.button(
        "💾 Save Attendance",
        type="primary"
    ):

        new_df = pd.DataFrame(
            attendance_data
        )

        # Prevent accidental duplicate entry
        if os.path.exists("attendance.csv"):

            existing_df = pd.read_csv(
                "attendance.csv"
            )

            duplicate = existing_df[
                existing_df["Date"].astype(str)
                == str(selected_date)
            ]

            if not duplicate.empty:

                st.warning(
                    "⚠️ Attendance for this date already exists."
                )

            else:

                new_df.to_csv(
                    "attendance.csv",
                    mode="a",
                    index=False,
                    header=False
                )

                st.success(
                    "✅ Attendance saved successfully."
                )

        else:

            new_df.to_csv(
                "attendance.csv",
                index=False
            )

            st.success(
                "✅ Attendance saved successfully."
            )


# ============================================================
# ATTENDANCE DASHBOARD
# ============================================================

if menu == "📊 Attendance Dashboard":

    st.header("📊 Attendance Analytics")

    # --------------------------------------------------------
    # CHECK ATTENDANCE FILE
    # --------------------------------------------------------

    if not os.path.exists("attendance.csv"):

        st.info(
            "ℹ️ No attendance records available yet."
        )

        st.stop()

    # --------------------------------------------------------
    # READ ATTENDANCE
    # --------------------------------------------------------

    data = pd.read_csv(
        "attendance.csv"
    )

    if data.empty:

        st.info(
            "ℹ️ Attendance file is empty."
        )

        st.stop()

    # --------------------------------------------------------
    # FILTER BY STUDENT
    # --------------------------------------------------------

    students = ["All Students"] + sorted(
        data["Register"].astype(str).unique().tolist()
    )

    selected_student = st.selectbox(
        "👨‍🎓 Select Student",
        students
    )

    if selected_student != "All Students":

        student_data = data[
            data["Register"].astype(str)
            == selected_student
        ]

    else:

        student_data = data.copy()

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    total = len(student_data)

    present = len(
        student_data[
            student_data["Status"] == "Present"
        ]
    )

    absent = len(
        student_data[
            student_data["Status"] == "Absent"
        ]
    )

    if total > 0:

        percentage = (
            present / total
        ) * 100

    else:

        percentage = 0

    # --------------------------------------------------------
    # METRICS
    # --------------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "📚 Total Classes",
            total
        )

    with col2:

        st.metric(
            "✅ Present",
            present
        )

    with col3:

        st.metric(
            "❌ Absent",
            absent
        )

    with col4:

        st.metric(
            "📈 Attendance",
            f"{percentage:.2f}%"
        )

    # --------------------------------------------------------
    # PIE CHART
    # --------------------------------------------------------

    summary = (
        student_data
        .groupby("Status")
        .size()
        .reset_index(name="Count")
    )

    fig = px.pie(

        summary,

        values="Count",

        names="Status",

        title="Attendance Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # --------------------------------------------------------
    # ATTENDANCE RECORDS
    # --------------------------------------------------------

    st.subheader(
        "📋 Attendance Records"
    )

    st.dataframe(
        student_data,
        use_container_width=True
    )

    # --------------------------------------------------------
    # DOWNLOAD
    # --------------------------------------------------------

    csv_data = student_data.to_csv(
        index=False
    )

    st.download_button(

        label="⬇️ Download Attendance CSV",

        data=csv_data,

        file_name="attendance_report.csv",

        mime="text/csv"
    )


# ============================================================
# MACHINE LEARNING DIAGRAM GENERATOR
# ============================================================

if menu == "📈 ML Diagram Generator":

    st.header(
        "📈 Machine Learning Diagram Generator"
    )

    st.write(
        "Select an algorithm to visualize its basic structure."
    )

    # --------------------------------------------------------
    # ALGORITHM
    # --------------------------------------------------------

    algo = st.selectbox(

        "Select Algorithm",

        [
            "Decision Tree",
            "Neural Network",
            "K-Means"
        ]
    )

    # --------------------------------------------------------
    # GRAPHVIZ
    # --------------------------------------------------------

    dot = graphviz.Digraph()

    dot.attr(
        rankdir="TB"
    )


    # ========================================================
    # DECISION TREE
    # ========================================================

    if algo == "Decision Tree":

        dot.node(
            "A",
            "Root"
        )

        dot.node(
            "B",
            "Feature < 5"
        )

        dot.node(
            "C",
            "Class A"
        )

        dot.node(
            "D",
            "Class B"
        )

        dot.edges(
            [
                "AB",
                "BC",
                "BD"
            ]
        )


    # ========================================================
    # NEURAL NETWORK
    # ========================================================

    elif algo == "Neural Network":

        dot.node(
            "I1",
            "Input 1"
        )

        dot.node(
            "I2",
            "Input 2"
        )

        dot.node(
            "H1",
            "Hidden 1"
        )

        dot.node(
            "H2",
            "Hidden 2"
        )

        dot.node(
            "O",
            "Output"
        )

        dot.edges(
            [
                ("I1", "H1"),
                ("I2", "H1"),
                ("H1", "H2"),
                ("H2", "O")
            ]
        )


    # ========================================================
    # K-MEANS
    # ========================================================

    elif algo == "K-Means":

        dot.node(
            "A",
            "Data Points"
        )

        dot.node(
            "B",
            "Cluster 1"
        )

        dot.node(
            "C",
            "Cluster 2"
        )

        dot.edges(
            [
                ("A", "B"),
                ("A", "C")
            ]
        )


    # --------------------------------------------------------
    # DISPLAY
    # --------------------------------------------------------

    st.graphviz_chart(
        dot,
        use_container_width=True
    )
