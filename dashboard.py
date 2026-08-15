import streamlit as st
from database import get_connection
import pandas as pd


def reset_filters():
    st.session_state.dashboard_branch = []
    st.session_state.dashboard_product = []
    st.session_state.dashboard_start_date = None
    st.session_state.dashboard_end_date = None

    st.session_state.dashboard_filters = {
        "branch": [],
        "product": [],
        "start_date": None,
        "end_date": None
    }

def show_dashboard():
    st.title('📜 Dashboard')
    # st.write(st.session_state.branch_id)

    conn = get_connection()
    cursor = conn.cursor()
    if "dashboard_filters" not in st.session_state:
        st.session_state.dashboard_filters={"branch":[],"product":[],"start_date":None,"end_date":None}

    filter_container = st.container(border=True,width='stretch', height='content')
    with filter_container:
            st.subheader("Filters")
            branch_list=["Chennai","Bangalore","Hyderabad","Delhi","Mumbai","Pune","Kolkata","Ahmedabad"]
            col1, col2, col3, col4=st.columns(4)
            with col1:
                if st.session_state.branch_id is None:
                    branch = st.multiselect("Branch",branch_list,key="dashboard_branch")
                else:
                    cursor.execute("SELECT branch_name FROM branches WHERE branch_id = %s",(st.session_state.branch_id,))
                    branch_name = cursor.fetchone()[0]
                    branch = st.multiselect("Branch",[branch_name],default=[branch_name],disabled=True,key="dashboard_branch")
                
    
            with col2:
                product = st.multiselect("Product",["DS","BA","DA","FSD","ML","AI","BI","SQL"], key="dashboard_product")
    
            with col3:
                start_date = st.date_input("Start Date", value=None,key="dashboard_start_date")
            with col4:
                end_date = st.date_input("End Date", value=None,key="dashboard_end_date")
            
            col_btn1, col_btn2 = st.columns([1, 1])
    
            with col_btn1:
                apply = st.button("Apply", type="primary", use_container_width=True, key="dashboard_apply")
              
    
            with col_btn2:
                reset = st.button("Reset", use_container_width=True, on_click=reset_filters)
    if apply:
        st.session_state.dashboard_filters={
            "branch": branch,
            "product": product,
            "start_date": start_date,
            "end_date": end_date
        }
        st.success("Filters applied successfully!")
    filters = st.session_state.dashboard_filters
    
    conditions = []
    params = []

    # Branch filter
    if st.session_state.branch_id is not None:
        conditions.append("c.branch_id = %s")
        params.append(st.session_state.branch_id)
    elif filters["branch"]:
        placeholders = ",".join(["%s"] * len(filters["branch"]))
        conditions.append(f"b.branch_name IN ({placeholders})")
        params.extend(filters["branch"])

    # Product filter
    if filters["product"]:
        placeholders = ",".join(["%s"] * len(filters["product"]))
        conditions.append(f"c.product_name IN ({placeholders})")
        params.extend(filters["product"])

    # Start date
    if filters["start_date"]:
        conditions.append("c.date >= %s")
        params.append(filters["start_date"])

    # End date
    if filters["end_date"]:
        conditions.append("c.date <= %s")
        params.append(filters["end_date"])


    # Create WHERE clause
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)
    else:
        where_clause = ""


    query = f"""
        SELECT
            COUNT(*) AS total_sales,
            COALESCE(SUM(c.gross_sales), 0) AS gross_sales,
            COALESCE(SUM(c.received_amount), 0) AS received_amount,
            COALESCE(SUM(c.pending_amount), 0) AS pending_amount,
            COALESCE(SUM(c.status = 'Open'), 0) AS open_sales,
            COALESCE(SUM(c.status = 'Close'), 0) AS closed_sales
        FROM customer_sales c
        JOIN branches b
            ON c.branch_id = b.branch_id
        {where_clause}
    """

    cursor.execute(query, tuple(params))

    details = cursor.fetchone()

    total_sales = details[0]
    gross_sales = details[1]
    received_amount = details[2]
    pending_amount = details[3]
    open_sales = details[4]
    closed_sales = details[5]


    if gross_sales:
            received_percentage = (received_amount / gross_sales) * 100
            pending_percentage = (pending_amount / gross_sales) * 100
    else:
        received_percentage = 0
        pending_percentage = 0
    
    # KPIs
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("💰 Gross Sales",f"₹ {gross_sales:,.2f}",f"Avg: {gross_sales/total_sales:.2f}",delta_arrow="off",delta_color="yellow",border=True)
    with col2:
        st.metric("💵 Received Amount", f"₹ {received_amount:,.2f}",f"{received_percentage:,.2f} %",border=True)
    with col3:
        st.metric( "⏳ Pending Amount",f"₹ {pending_amount:,.2f}",f"{-pending_percentage:,.2f} %",border=True)


    col4, col5, col6 = st.columns(3)
    with col4:
        st.metric("👥 Total Sales",f"{total_sales:,}",border=True)
    with col5:
        st.metric("🟢 Open Sales",f"{open_sales:,}",border=True)
    with col6:
        st.metric("🔵 Closed Sales",f"{closed_sales:,}",border=True)


    product_query = f"""
            SELECT
                c.product_name,
                COUNT(*) AS sales_count,
                COALESCE(SUM(c.gross_sales), 0) AS gross_sales
            FROM customer_sales c
            JOIN branches b
                ON c.branch_id = b.branch_id
            {where_clause}
            GROUP BY c.product_name
            ORDER BY gross_sales DESC
        """
    
    cursor.execute(product_query, tuple(params))
    product_result = cursor.fetchall()


    col1, col2 = st.columns(2)
    # sales chart
    with col1:
        st.subheader("📊 Sales Status")
        chart_data = {
            "Status": ["Open", "Closed"],
            "Sales": [open_sales, closed_sales]}

        st.bar_chart(chart_data,x="Status",y="Sales",horizontal=True,height=250)

    #Product chart
    with col2:
        st.subheader("📦 Sales by Product")
        if product_result:
            product_data = {
                "Product": [row[0] for row in product_result],
                "Gross Sales": [float(row[2]) for row in product_result]}

            st.bar_chart(product_data,x="Product",y="Gross Sales",horizontal=True)
        else:
            st.info("No sales data available for the selected filters.")


    st.subheader("🧾 Recent Sales")

    recent_query = f"""
        SELECT
            c.sale_id,
            c.customer_name,
            c.product_name,
            c.gross_sales,
            c.received_amount,
            c.pending_amount,
            c.status,
            c.date,
            b.branch_name
        FROM customer_sales c
        JOIN branches b
            ON c.branch_id = b.branch_id
        {where_clause}
        ORDER BY c.date DESC
        LIMIT 10
    """
    cursor.execute(recent_query, tuple(params))
    recent_sales = cursor.fetchall()
    if recent_sales:

        columns = ["Sale ID","Customer","Product","Gross Sales","Received","Pending","Status",  "Date","Branch"]

        df = pd.DataFrame(recent_sales,columns=columns)

        st.dataframe(df,use_container_width=True,hide_index=True)
    else:
        st.info("No sales records found for the selected filters.")

    cursor.close()
    conn.close()
    