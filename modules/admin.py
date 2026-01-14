import streamlit as st
import pandas as pd
from db_connection import (
    get_stats, get_all_users, add_user, update_user, delete_user,
    get_all_buses, add_bus, update_bus, delete_bus,
    get_all_routes, add_route, update_route, delete_route,
    get_all_schedules, add_schedule, delete_schedule,
    get_all_complaints, update_complaint_status, delete_complaint
)
from datetime import time
import io

def download_csv(df, filename):
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label=f"📥 Download {filename} as CSV",
        data=csv,
        file_name=filename,
        mime='text/csv',
        key=f"dl_{filename}"
    )

def show_admin_panel():
    st.markdown("# 🎛️ Admin Dashboard")
    st.markdown("### 📊 Quick Stats")
    
    stats = get_stats()
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{stats['users']}</div>
                <div>👥 Students</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{stats['buses']}</div>
                <div>🚌 Buses</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{stats['routes']}</div>
                <div>🛣️ Routes</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{stats['pending']}</div>
                <div>📝 Pending</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    import plotly.express as px
    
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        df_stats = pd.DataFrame({
            'Category': ['Students', 'Buses', 'Routes'],
            'Count': [stats['users'], stats['buses'], stats['routes']]
        })
        fig_bar = px.bar(df_stats, x='Category', y='Count', 
                         title="Overall System Stats",
                         color='Category',
                         color_discrete_sequence=['#FF6B00', '#FF8C00', '#FFA500'])
        st.plotly_chart(fig_bar, use_container_width=True)
        
    with chart_col2:
        complaint_data = pd.DataFrame({
            'Status': ['Pending', 'Resolved'],
            'Count': [stats['pending'], stats.get('resolved', 0)]
        })
        fig_pie = px.pie(complaint_data, values='Count', names='Status', 
                         title="Complaints Overview",
                         color='Status',
                         color_discrete_map={'Pending': '#FF6B00', 'Resolved': '#4CAF50'})
        st.plotly_chart(fig_pie, use_container_width=True)

    st.markdown("---")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["👥 Users", "🚌 Buses", "🛣️ Routes", "📅 Schedules", "📝 Complaints"])
    
    with tab1:
        st.markdown("### 👥 User Management")
        col1, col2 = st.columns([2, 1])
        with col1:
            users = get_all_users()
            if users:
                df = pd.DataFrame(users)
                st.dataframe(df[['id', 'student_id', 'name', 'role']], use_container_width=True, hide_index=True)
                download_csv(df, "users_data.csv")
        with col2:
            st.markdown("**Add User**")
            with st.form("add_user"):
                sid = st.text_input("Student ID")
                name = st.text_input("Name")
                pwd = st.text_input("Password", type="password")
                role = st.selectbox("Role", ["student", "admin"])
                if st.form_submit_button("➕ Add"):
                    if add_user(sid, name, pwd, role):
                        st.success("Added!")
                        st.rerun()
        if users:
            with st.expander("🗑️ Delete User"):
                del_id = st.selectbox("Select User", [(u['id'], u['name']) for u in users], format_func=lambda x: f"{x[0]} - {x[1]}")
                if st.button("Delete", key="del_user"):
                    delete_user(del_id[0])
                    st.rerun()
    
    with tab2:
        st.markdown("### 🚌 Bus Management")
        col1, col2 = st.columns([2, 1])
        with col1:
            buses = get_all_buses()
            if buses:
                df = pd.DataFrame(buses)
                st.dataframe(df, use_container_width=True, hide_index=True)
                download_csv(df, "buses_data.csv")
        with col2:
            st.markdown("**Add Bus**")
            with st.form("add_bus"):
                bus_num = st.text_input("Bus Number")
                cap = st.number_input("Capacity", value=50)
                status = st.selectbox("Status", ["active", "maintenance"])
                driver = st.text_input("Driver Name")
                if st.form_submit_button("➕ Add"):
                    if add_bus(bus_num, cap, status, driver):
                        st.success("Added!")
                        st.rerun()
        if buses:
            with st.expander("🗑️ Delete Bus"):
                del_id = st.selectbox("Select Bus", [(b['id'], b['bus_number']) for b in buses], format_func=lambda x: f"{x[1]}")
                if st.button("Delete", key="del_bus"):
                    delete_bus(del_id[0])
                    st.rerun()
    
    with tab3:
        st.markdown("### 🛣️ Route Management")
        col1, col2 = st.columns([2, 1])
        with col1:
            routes = get_all_routes()
            if routes:
                df = pd.DataFrame(routes)
                st.dataframe(df, use_container_width=True, hide_index=True)
                download_csv(df, "routes_data.csv")
        with col2:
            st.markdown("**Add Route**")
            with st.form("add_route"):
                rname = st.text_input("Route Name")
                start = st.text_input("Start Point")
                end = st.text_input("End Point")
                if st.form_submit_button("➕ Add"):
                    if add_route(rname, start, end):
                        st.success("Added!")
                        st.rerun()
        if routes:
            with st.expander("🗑️ Delete Route"):
                del_id = st.selectbox("Select Route", [(r['id'], r['route_name']) for r in routes], format_func=lambda x: f"{x[1]}")
                if st.button("Delete", key="del_route"):
                    delete_route(del_id[0])
                    st.rerun()
    
    with tab4:
        st.markdown("### 📅 Schedule Management")
        schedules = get_all_schedules()
        if schedules:
            df_schedules = pd.DataFrame(schedules)
            download_csv(df_schedules, "schedules_data.csv")
            for s in schedules:
                dep = s.get('departure_time')
                arr = s.get('arrival_time')
                if dep:
                    if hasattr(dep, 'strftime'):
                        dep = dep.strftime("%I:%M %p")
                    else:
                        h = int(dep.total_seconds() // 3600)
                        m = int((dep.total_seconds() % 3600) // 60)
                        dep = f"{h:02d}:{m:02d}"
                if arr:
                    if hasattr(arr, 'strftime'):
                        arr = arr.strftime("%I:%M %p")
                    else:
                        h = int(arr.total_seconds() // 3600)
                        m = int((arr.total_seconds() % 3600) // 60)
                        arr = f"{h:02d}:{m:02d}"
                st.markdown(f"""
                <div class="card">
                    <strong>{s.get('route_name')}</strong> - {s.get('bus_number')} | 
                    {dep} → {arr}
                </div>
                """, unsafe_allow_html=True)
        st.markdown("**Add Schedule**")
        routes = get_all_routes()
        buses = get_all_buses()
        with st.form("add_schedule"):
            col1, col2 = st.columns(2)
            with col1:
                route_opt = {r['route_name']: r['id'] for r in routes}
                sel_route = st.selectbox("Route", list(route_opt.keys()) if route_opt else ["No routes"])
                dep_time = st.time_input("Departure", value=time(7, 30))
            with col2:
                bus_opt = {b['bus_number']: b['id'] for b in buses}
                sel_bus = st.selectbox("Bus", list(bus_opt.keys()) if bus_opt else ["No buses"])
                arr_time = st.time_input("Arrival", value=time(8, 40))
            if st.form_submit_button("➕ Add"):
                if route_opt and bus_opt:
                    add_schedule(route_opt[sel_route], bus_opt[sel_bus], dep_time.strftime("%H:%M"), arr_time.strftime("%H:%M"))
                    st.success("Added!")
                    st.rerun()
    
    with tab5:
        st.markdown("### 📝 Complaint Management")
        complaints = get_all_complaints()
        if complaints:
            df_complaints = pd.DataFrame(complaints)
            download_csv(df_complaints, "complaints_data.csv")
            for c in complaints:
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"""
                    **{c['complaint_type']}** - {c.get('student_name', c['student_id'])}  
                    *{c.get('description', '')[:80]}...*
                    """)
                with col2:
                    new_status = st.selectbox("Status", ["Pending", "Resolved"], 
                                               index=0 if c['status'] == 'Pending' else 1,
                                               key=f"status_{c['id']}")
                    if new_status != c['status']:
                        update_complaint_status(c['id'], new_status)
                        st.rerun()
                with col3:
                    if st.button("🗑️", key=f"del_comp_{c['id']}"):
                        delete_complaint(c['id'])
                        st.rerun()
                st.markdown("---")
        else:
            st.info("No complaints")
