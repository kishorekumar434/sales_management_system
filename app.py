import streamlit as st
from auth import login
from dashboard import show_dashboard
from sales import new_sales
from payment import add_payment
from report import show_report
import time

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

st.set_page_config(layout="wide")

# st.title('Sales Management System')
if st.session_state.logged_in:    
    with st.sidebar:
        st.title('Sales Management System')
  
        st.divider()
        if st.button("🏠 Dashboard", use_container_width=True):
            st.session_state.page = "Dashboard"
        if st.button("🛒 Add Sales", use_container_width=True):
            st.session_state.page = "Sales"

        if st.button("💰 Payment", use_container_width=True):
            st.session_state.page = "Payment"

        if st.button("📈 Reports", use_container_width=True):
            st.session_state.page = "Report"

        st.divider()
        st.write(f"👤 {st.session_state.username}")
        st.caption(st.session_state.role)      
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()


    # page=st.sidebar.radio('Go To',['Dashboard','Sales', 'Payment','Report'])
    if st.session_state.page=='Dashboard':
        show_dashboard()
    elif st.session_state.page=='Sales':
        new_sales(branch_id=st.session_state.branch_id)
    elif st.session_state.page=='Payment':
        add_payment()
    elif st.session_state.page=='Report':
        show_report()
   
else:
    col_left, col_center, col_right= st.columns([0.8,1.5,0.8])

    with col_center:
        st.title('Sales Management System')
        username= st.text_input('Username')
        password= st.text_input('Password', type='password')

        btn_left, btn_center, btn_right = st.columns([1, 2, 1])

        with btn_center:
            login_clicked = st.button("Login ", type="primary", use_container_width=True)
       
        if login_clicked:
            
            if not username or not password:
                st.warning('Please enter your username and password')
            else:
                user=login(username, password)
                # user=login('superadmin', 'super123')
            
                if user:
                    st.success('Login Sucessful')
                    st.session_state.logged_in = True
                    st.session_state.user_id=user['user_id']
                    st.session_state.username=user['username']
                    st.session_state.role=user['role']
                    st.session_state.branch_id=user['branch_id']
                    st.write(user)
                    # time.sleep(1)
                    st.rerun()
                else:
                    st.error('Invalid Username or Password')

