import streamlit as st
import pandas as pd
from datetime import datetime
from db_connection import (
    get_all_routes, get_all_schedules, add_complaint, 
    get_complaints_by_student
)

def show_student_panel():
    st.markdown("# 👨‍🎓 Student Dashboard")
    
    tab1, tab2, tab3 = st.tabs(["📅 Bus Schedules", "📝 Submit Complaint", "📋 My Complaints"])
    
    user = st.session_state.user_data
    
    with tab1:
        st.markdown("### 🚌 Available Schedules")
        schedules = get_all_schedules()
        if schedules:
            for s in schedules:
                dep = s.get('departure_time')
                arr = s.get('arrival_time')
                if dep and hasattr(dep, 'total_seconds'):
                    h = int(dep.total_seconds() // 3600)
                    m = int((dep.total_seconds() % 3600) // 60)
                    dep = f"{h:02d}:{m:02d}"
                if arr and hasattr(arr, 'total_seconds'):
                    h = int(arr.total_seconds() // 3600)
                    m = int((arr.total_seconds() % 3600) // 60)
                    arr = f"{h:02d}:{m:02d}"
                
                st.markdown(f"""
                <div class="card">
                    <strong>{s.get('route_name')}</strong> - {s.get('bus_number')} <br>
                    <span style="color: #FF6B00;">Departure: {dep}</span> | 
                    <span style="color: #4CAF50;">Arrival: {arr}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No schedules available")

    with tab2:
        st.markdown("### 📝 Submit a Complaint")
        routes = get_all_routes()
        route_options = {r['route_name']: r['id'] for r in routes}
        
        with st.form("complaint_form"):
            selected_route = st.selectbox("Select Route", list(route_options.keys()) if route_options else ["No routes"])
            comp_type = st.selectbox("Complaint Type", ["Bus Delay", "Driver Behavior", "Cleanliness", "Overcrowding", "Other"])
            desc = st.text_area("Description")
            
            if st.form_submit_button("Submit"):
                if route_options and desc:
                    if add_complaint(user['student_id'], route_options[selected_route], comp_type, desc):
                        st.success("Complaint submitted successfully!")
                    else:
                        st.error("Failed to submit complaint")
                else:
                    st.warning("Please fill all fields")

    with tab3:
        st.markdown("### 📋 My Recent Complaints")
        complaints = get_complaints_by_student(user['student_id'])
        if complaints:
            for c in complaints:
                status_class = "status-pending" if c['status'] == 'Pending' else "status-resolved"
                st.markdown(f"""
                <div class="card">
                    <div style="display: flex; justify-content: space-between;">
                        <strong>{c['complaint_type']}</strong>
                        <span class="{status_class}">{c['status']}</span>
                    </div>
                    <p style="margin: 5px 0;">Route: {c['route_name']}</p>
                    <p style="color: #666; font-size: 0.9rem;">{c['description']}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("You haven't submitted any complaints yet.")
