import streamlit as st
from db_connection import authenticate_user, init_database

# Fixed Admin Credentials
ADMIN_ID = "admin"
ADMIN_PASS = "admin123"

def show_login():
    """Show login form"""
    user_type = st.session_state.user_type
    
    st.markdown(f"""
        <div style="text-align: center; margin-bottom: 2rem; position: relative;">
            <h1>🚌 Shuttleflow</h1>
            <h3>{'👨‍🎓 Student' if user_type == 'student' else '👨‍💼 Admin'} Login</h3>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        with st.form("login_form"):
            if user_type == 'student':
                user_id = st.text_input("Student ID", placeholder="e.g., 011231001")
            else:
                user_id = st.text_input("Admin ID", placeholder="Enter admin ID")
            
            password = st.text_input("Password", type="password", placeholder="Enter password")
            
            submitted = st.form_submit_button("🔐 Login", use_container_width=True)
            
            if submitted:
                if user_id and password:
                    if user_type == 'admin':
                        # Fixed admin credentials
                        if user_id == ADMIN_ID and password == ADMIN_PASS:
                            # Initialize database on admin login
                            init_database()
                            st.session_state.logged_in = True
                            st.session_state.user_data = {'name': 'Administrator', 'student_id': 'admin'}
                            st.success("✅ Login successful!")
                            st.rerun()
                        else:
                            st.error("❌ Invalid admin credentials")
                    else:
                        # Student login from database
                        user = authenticate_user(user_id, password)
                        if user:
                            st.session_state.logged_in = True
                            st.session_state.user_data = user
                            st.success("✅ Login successful!")
                            st.rerun()
                        else:
                            st.error("❌ Invalid credentials")
                else:
                    st.warning("⚠️ Please fill all fields")
        
        # Back button
        if st.button("← Back", use_container_width=True):
            st.session_state.user_type = None
            st.rerun()
