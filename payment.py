from database import get_connection
import streamlit as st
from datetime import date



def add_payment():
    st.header('Payments of Customer')
    conn= get_connection()
    cursor= conn.cursor()

    col1, col2=st.columns([0.4,1.6 ])
    with col1:
        search=st.text_input('Search customer',placeholder='Name/Mobile number')
    cursor.execute('SELECT sale_id,customer_name, mobile_number,gross_sales,received_amount, pending_amount FROM customer_sales WHERE customer_name LIKE %s OR mobile_number LIKE %s LIMIT 21', (f"%{search}%",f"%{search}%"))
    
    search_customer=cursor.fetchall()
    # st.write(search_customer)
    list_customer=[f"{i[0]} | {i[1]} | {i[2]} | Gross:{i[3]} | Received:{i[4]} | Pending:{i[5]}" for i in search_customer]
    with col2:
        select_customer=st.selectbox("Select Customer Detail", list_customer,index=None)
    if select_customer:
        sale_id=int(select_customer.split(" | ")[0])
    else:
        sale_id=None

    payment_method=['Cash','Card','UPI']
    payment_method=st.selectbox("Payment Method", payment_method, index=None)
    amount_paid=st.number_input('Amount Paid')
    payment_date=st.date_input('Payment Date', value=date.today())
    # st.write(payment_method,amount_paid, sale_id)
    left_submit, center_submit, right_submit= st.columns(3)
    with center_submit:
        submit_clicked= st.button("Submit Payment", type="primary",use_container_width=True)
    if submit_clicked:
        if not sale_id:
            st.warning('Please Select the Customer')
        elif not payment_method:
            st.warning('Please Select the Payment Method')
        elif amount_paid <= 0:
            st.warning('Please Enter the Amount Paid')
        
        else:            
            cursor.execute('SELECT gross_sales, received_amount, pending_amount FROM customer_sales WHERE sale_id=%s',(sale_id,))
            details=cursor.fetchone()
            if amount_paid > details[2]:
                st.error(f"Amount exceeds {float(details[2])-amount_paid} than Pending amount")
                return
                

            cursor.execute("INSERT INTO payment_splits(sale_id,payment_date,amount_paid,payment_method) values(%s,%s,%s,%s)",(sale_id,payment_date, amount_paid, payment_method))
            conn.commit()

            

            st.toast(f'Payment Added Successfully for {select_customer.split(" | ")[1]}'.title())
            col1, col2, col3 = st.columns(3)

            col1.metric("Gross Sale", f"₹ {details[0]:,.2f}")
            col2.metric("Received", f"₹ {(float(details[1]) + amount_paid):,.2f}")
            col3.metric("Pending", f"₹ {(float(details[2]) - amount_paid):,.2f}")
            cursor.close()
            conn.close()
        
