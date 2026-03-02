import streamlit as st
import sqlite3
from datetime import datetime

# ---------------- DATABASE ----------------
conn = sqlite3.connect("infrastructure.db", check_same_thread=False)
c = conn.cursor()

# Create Tables
c.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS servers(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    ip TEXT,
    status TEXT
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS devices(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    type TEXT,
    status TEXT
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS tickets(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    issue TEXT,
    status TEXT,
    created_at TEXT
)
""")

conn.commit()

# ---------------- SESSION ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------------- LOGIN FUNCTION ----------------
def login():
    st.title("🔐 Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        c.execute("SELECT * FROM users WHERE username=? AND password=?",
                  (username, password))
        user = c.fetchone()

        if user:
            st.session_state.logged_in = True
            st.success("Login Successful")
            st.rerun()
        else:
            st.error("Invalid Username or Password")


# ---------------- REGISTER FUNCTION ----------------
def register():
    st.title("📝 Register")

    new_user = st.text_input("New Username")
    new_pass = st.text_input("New Password", type="password")

    if st.button("Register"):
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                      (new_user, new_pass))
            conn.commit()
            st.success("User Registered Successfully")
        except:
            st.error("Username Already Exists")


# ---------------- MAIN APP ----------------
if not st.session_state.logged_in:

    option = st.selectbox("Select Option", ["Login", "Register"])

    if option == "Login":
        login()
    else:
        register()

else:
    # After Login
    st.set_page_config(page_title="IT Infrastructure System", layout="wide")
    st.title("💻 IT Infrastructure Management System")

    st.sidebar.success("Logged In")

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    menu = st.sidebar.selectbox("Menu",
                                ["Dashboard", "Servers", "Devices", "Tickets"])

    # ---------------- DASHBOARD ----------------
    if menu == "Dashboard":
        st.subheader("System Overview")

        c.execute("SELECT COUNT(*) FROM servers")
        server_count = c.fetchone()[0]

        c.execute("SELECT COUNT(*) FROM devices")
        device_count = c.fetchone()[0]

        c.execute("SELECT COUNT(*) FROM tickets WHERE status='Open'")
        open_tickets = c.fetchone()[0]

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Servers", server_count)
        col2.metric("Total Devices", device_count)
        col3.metric("Open Tickets", open_tickets)

    # ---------------- SERVERS ----------------
    elif menu == "Servers":
        st.subheader("Manage Servers")

        name = st.text_input("Server Name")
        ip = st.text_input("IP Address")
        status = st.selectbox("Status", ["Active", "Down"])

        if st.button("Add Server"):
            c.execute("INSERT INTO servers (name, ip, status) VALUES (?, ?, ?)",
                      (name, ip, status))
            conn.commit()
            st.success("Server Added Successfully")

        st.subheader("Server List")
        c.execute("SELECT * FROM servers")
        data = c.fetchall()
        st.table(data)

    # ---------------- DEVICES ----------------
    elif menu == "Devices":
        st.subheader("Manage Network Devices")

        name = st.text_input("Device Name")
        dtype = st.text_input("Device Type (Router/Switch)")
        status = st.selectbox("Status", ["Working", "Faulty"])

        if st.button("Add Device"):
            c.execute("INSERT INTO devices (name, type, status) VALUES (?, ?, ?)",
                      (name, dtype, status))
            conn.commit()
            st.success("Device Added Successfully")

        st.subheader("Device List")
        c.execute("SELECT * FROM devices")
        data = c.fetchall()
        st.table(data)

    # ---------------- TICKETS ----------------
    elif menu == "Tickets":
        st.subheader("Raise Support Ticket")

        issue = st.text_area("Describe Issue")

        if st.button("Submit Ticket"):
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("INSERT INTO tickets (issue, status, created_at) VALUES (?, ?, ?)",
                      (issue, "Open", created_at))
            conn.commit()
            st.success("Ticket Submitted")

        st.subheader("Ticket List")
        c.execute("SELECT * FROM tickets")
        data = c.fetchall()
        st.table(data)