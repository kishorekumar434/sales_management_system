from database import get_connection
import streamlit as st
from datetime import date 






def new_sales(branch_id=None):
    if "inbox_text" not in st.session_state and "inbox_mobile" not in st.session_state and "inbox_course" not in st.session_state:
        st.session_state.inbox_text = ""
        st.session_state.inbox_mobile = ""
        st.session_state.inbox_course = None

    if "new_sale" not in st.session_state:
        st.session_state.new_sale={}

    st.header('Add Sales')
    # st.write(branch_id)
    conn=get_connection()
    cursor=conn.cursor()
    cursor.execute("SELECT * from branches")
    fetch_branch=cursor.fetchall()
    print(fetch_branch)

    #branch selection for super admin and defalt for admins
    branches=[i[1] for i in fetch_branch if not branch_id ]
    if not branch_id:
        selected_branch=st.selectbox("Branch Name",branches, index=None)
    else:
        selected_branch=st.selectbox('Branch Name *', fetch_branch[branch_id-1][1],index=0, disabled=True)

    col1_sale, col2_sale=st.columns(2)

    with col1_sale:
        name=st.text_input("Student Name *",key="inbox_text")
        mobile=st.text_input("Mobile Number *", key="inbox_mobile")
        join_date=st.date_input("Joining Date", value=date.today())
        

    with col2_sale:
        cursor.execute("SELECT course_name,course_fee FROM courses")
        fetch_course=cursor.fetchall()
        courses=[i[0] for i in fetch_course]
        selected_course=st.selectbox("Course Selection *",courses, index=None,key="inbox_course")
     
        if selected_course!=None:
            course_dict = dict(fetch_course)
            course_fee = course_dict.get(selected_course, 0)
        else:
            course_fee=0
        gross_sale=st.text_input("Gross Sale",value=course_fee,disabled=True)
        status= st.text_input("Status", value="Open", disabled=True)

    left_submit, center_submit, right_submit= st.columns(3)
    with center_submit:        
        submit_clicked= st.button("Submit", type="primary",use_container_width=True)
    if submit_clicked:
        if not selected_branch and not branch_id:
            st.warning("Please select a Branch")
        elif not name:
            st.warning("Please enter Student Name")
        elif not mobile:
            st.warning("Please enter Mobile Number")

        elif not selected_course:
            st.warning("Please select a Course")

        else:   
            if not branch_id:
                cursor.execute("SELECT branch_id FROM branches WHERE branch_name=%s",(selected_branch,))
                branch_id=cursor.fetchone()[0]
            
            sale_data = {
                "branch_id": branch_id,"customer_name": name,
                "mobile_number": mobile,"product_name": selected_course,"gross_sales": course_fee,
                "sale_date": join_date,"status": status
            }

            cursor.execute("INSERT INTO customer_sales(branch_id,date,customer_name,mobile_number, product_name,gross_sales, status) values(%s,%s,%s,%s,%s,%s,%s)",(sale_data['branch_id'],sale_data['sale_date'],sale_data['customer_name'],sale_data['mobile_number'],sale_data['product_name'],sale_data['gross_sales'],sale_data['status']))
            conn.commit()
            cursor.close()
            conn.close() 
            st.success("Sale Added Successfully")
            st.write(sale_data)
         
            

    
        





