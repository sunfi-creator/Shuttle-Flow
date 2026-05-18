import streamlit as st
from db_connection import get_connection, init_database
from modules.login import show_login
from modules.student import show_student_panel
from modules.admin import show_admin_panel

st.set_page_config(
    page_title="Shuttleflow",
    page_icon="🚌",
    layout="wide"
)

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #fff5e6 0%, #ffffff 100%);
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FF6B00 0%, #FF8C00 100%);
    }
    
    [data-testid="stSidebar"] * {
        color: white !important;
    }
    
    h1, h2, h3 {
        color: #FF6B00 !important;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #FF6B00 0%, #FF8C00 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #FF8C00 0%, #FFA500 100%);
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(255, 107, 0, 0.3);
    }
    
    .stTextInput > div > div > input,
    .stSelectbox > div > div,
    .stTextArea > div > div > textarea {
        border: 2px solid #FFE0B2 !important;
        border-radius: 10px !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #FF6B00 !important;
        box-shadow: 0 0 0 2px rgba(255, 107, 0, 0.2) !important;
    }
    
    .card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 4px 15px rgba(255, 107, 0, 0.1);
        border-left: 4px solid #FF6B00;
        margin-bottom: 1rem;
    }
    
    .stat-card {
        background: linear-gradient(135deg, #FF6B00, #FF8C00);
        color: white;
        border-radius: 15px;
        padding: 1.5rem;
        text-align: center;
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 700;
    }
    
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
    }
    
    .stSuccess {
        background: #E8F5E9;
        border-left: 4px solid #4CAF50;
    }
    
    .stError {
        background: #FFEBEE;
        border-left: 4px solid #F44336;
    }
    
    .stTabs [data-baseweb="tab"] {
        color: #FF6B00;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background: #FF6B00 !important;
        color: white !important;
        border-radius: 10px;
    }
    
    .status-pending {
        background: #FFF3E0;
        color: #FF6B00;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-weight: 600;
    }
    
    .status-resolved {
        background: #E8F5E9;
        color: #4CAF50;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-weight: 600;
    }
    .developer-box {
        background: linear-gradient(135deg, #FF6B00 0%, #FF8C00 100%);
        color: white !important;
        padding: 1rem;
        border-radius: 12px;
        text-align: center;
        margin-top: 1rem;
        border: 2px solid #ffffff;
        box-shadow: 0 4px 10px rgba(0,0,0,0.2);
    }
    .developer-box h4 {
        color: white !important;
        margin: 0;
        font-size: 1.1rem;
    }
    .developer-box p {
        color: #FFE0B2 !important;
        margin: 0;
        font-weight: 600;
    }
    
    /* =========================================================================
       📱 Mobile-First Responsive Stylesheet
       ========================================================================= */
    @media (max-width: 768px) {
        /* Force Streamlit columns to stack vertically on mobile screens */
        [data-testid="column"] {
            width: 100% !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
            margin-bottom: 1rem !important;
        }
        
        /* Optimize header sizes for mobile readability */
        h1 {
            font-size: 2rem !important;
        }
        h2 {
            font-size: 1.6rem !important;
        }
        h3 {
            font-size: 1.2rem !important;
        }
        
        /* Adjust stats counter values for mobile views */
        .stat-number {
            font-size: 2rem !important;
        }
        
        /* Reduce padding inside cards to maximize horizontal screen real estate */
        .card {
            padding: 1rem !important;
        }
        .stat-card {
            padding: 1.2rem 1rem !important;
        }
        
        /* Prevent UI squeezing inside flex containers (e.g. complaint cards) */
        .card [style*="display: flex"] {
            flex-wrap: wrap !important;
            gap: 8px !important;
        }
        
        /* Adjust the tabs width for mobile scrolling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 5px !important;
        }
        .stTabs [data-baseweb="tab"] {
            padding: 0.5rem 0.75rem !important;
            font-size: 0.9rem !important;
        }
    }
</style>
""", unsafe_allow_html=True)

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_type' not in st.session_state:
    st.session_state.user_type = None
if 'user_data' not in st.session_state:
    st.session_state.user_data = None

with st.sidebar:
    st.markdown("# 🚌 Shuttleflow")
    st.markdown("---")
    
    if not st.session_state.logged_in:
        st.markdown("### Select Login Type")
        
        if st.button("👨‍🎓 Student Login", use_container_width=True):
            st.session_state.user_type = 'student'
            st.rerun()
        
        st.markdown("")
        
        if st.button("👨‍💼 Admin Login", use_container_width=True):
            st.session_state.user_type = 'admin'
            st.rerun()
    else:
        user = st.session_state.user_data
        st.markdown(f"### 👤 {user.get('name', 'User')}")
        st.markdown(f"*{st.session_state.user_type.capitalize()}*")
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_type = None
            st.session_state.user_data = None
            st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.markdown("""
        <div class="developer-box">
            <h4>Developed By</h4>
            <p>Sazzad Sunfi</p>
            <p>ID: 0152310002</p>
        </div>
    """, unsafe_allow_html=True)

if not st.session_state.logged_in:
    if st.session_state.user_type:
        show_login()
    else:
        st.markdown("""
            <div style="text-align: center; padding: 3rem;">
                <h1 style="font-size: 3rem; color: #FF6B00;">🚌 Shuttleflow</h1>
                <p style="font-size: 1.25rem; color: #666;">
                    United International University
                </p>
                <br>
                <p style="color: #888;">
                    👈 Select login type from sidebar
                </p>
            </div>
        """, unsafe_allow_html=True)
else:
    if st.session_state.user_type == 'student':
        show_student_panel()
    else:
        show_admin_panel()
