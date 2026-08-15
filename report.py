import streamlit as st
from database import get_connection
import pandas as pd


def show_report():
    st.title("📑 Reports")
    conn = get_connection()
    cursor = conn.cursor()
    branch_id = st.session_state.branch_id
    branch_id = 2

    if branch_id is None:
        st.info("👑 Super Admin Report")
    else:
        cursor.execute("""SELECT branch_name FROM branches WHERE branch_id = %s """,         (branch_id,))
        result = cursor.fetchone()
        if result:
            st.info(f"🏢 Branch Admin Report — {result[0]}")
        else:
            st.error("Branch not found.")
            cursor.close()
            conn.close()
            return

    #report sekect


    st.subheader("Select Report")

    report = st.selectbox(
        "Choose a report",
        [
            "All Customer Sales",
            "All Branches",
            "All Payment Splits",
            "All Open Status Customers",
            "All Closed Status Customers",

            "Sales + Branch Name",
            "Sales + Total Payment Received",
            "Branch-wise Gross Sales",
            "Sales + Payment Method",
            "Sales + Branch Admin Name",

            "Pending Amount > ₹5,000",
            "Top 3 Highest Gross Sales",
            "Highest Gross Sales Branch",
            "Monthly Sales Summary",
            "Payment Method-wise Collection"
        ]
    )

    st.divider()
    ##################################ALL CUSTOMER SALES#############################
    if report == "All Customer Sales":

        st.subheader("📋 All Customer Sales")

        if branch_id is None:
            query = """
                SELECT *
                FROM customer_sales
            """
            cursor.execute(query)

        else:
            query = """
                SELECT *
                FROM customer_sales
                WHERE branch_id = %s
            """
            cursor.execute(query, (branch_id,))

        result = cursor.fetchall()

        if result:
            columns = [desc[0] for desc in cursor.description]
         
            df = pd.DataFrame(result, columns=columns)
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No customer sales records found.")

    #############################ALL BRANCH ####################################
    elif report == "All Branches":
        st.subheader("🏢 All Branches")
        if branch_id is None:
            query = """SELECT * FROM branches"""
            cursor.execute(query)
        else:
            query = """SELECT * FROM branches WHERE branch_id = %s"""
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result,columns=columns)
            st.dataframe(df, use_container_width=True,hide_index=True)
        else:
            st.info("No branch records found.")
    ##########################################ALL Payment Splits#############################
    elif report == "All Payment Splits":
        st.subheader("💳 All Payment Splits")
        if branch_id is None:
            query = """SELECT p.* FROM payment_splits p"""
            cursor.execute(query)

        else:
            query = """SELECT p.*FROM payment_splits p JOIN customer_sales c ON p.sale_id = c.sale_id WHERE c.branch_id = %s"""
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result, columns=columns)
            st.dataframe(df,use_container_width=True,hide_index=True)
        else:
            st.info("No payment split records found.")

#########################open sales#########################
    elif report == "All Open Status Customers":
        st.subheader("🟢 Open Sales")
        if branch_id is None:
            query = """SELECT * FROM customer_sales WHERE status = 'Open'"""
            cursor.execute(query)
        else:
            query = """SELECT * FROM customer_sales WHERE branch_id = %s AND status = 'Open'"""
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result,columns=columns)
            st.dataframe(df,use_container_width=True,hide_index=True)
        else:
            st.info("No open sales found.")
##########################closed sales#################
    elif report == "All Closed Status Customers":
        st.subheader("🔵 Closed Sales")
        if branch_id is None:

            query = """SELECT * FROM customer_sales WHERE status = 'Close'"""
            cursor.execute(query)
        else:
            query = """SELECT * FROM customer_sales WHERE branch_id = %s AND status = 'Close'"""
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result,columns=columns)
            st.dataframe(df,use_container_width=True,hide_index=True)
        else:
            st.info("No closed sales found.")


    #######################"Sales + Branch Name"###############################3333
    elif report == "Sales + Branch Name":
        st.subheader("🔗 Sales + Branch Name")
        if branch_id is None:
            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    c.received_amount,
                    c.status,
                    c.date,
                    b.branch_name
                FROM customer_sales c
                JOIN branches b
                    ON c.branch_id = b.branch_id
                ORDER BY c.date DESC
            """
            cursor.execute(query)
        else:
            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    c.received_amount,
                    c.status,
                    c.date,
                    b.branch_name
                FROM customer_sales c
                JOIN branches b
                    ON c.branch_id = b.branch_id
                WHERE c.branch_id = %s
                ORDER BY c.date DESC
            """
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result, columns=columns)
            st.dataframe(df,use_container_width=True,hide_index=True)
        else:
            st.info("No sales records found.")

    ################################Sales + Total Payment Received##########################
    elif report == "Sales + Total Payment Received":

        st.subheader("💰 Sales + Total Payment Received")

        if branch_id is None:

            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    COALESCE(SUM(p.amount_paid), 0) AS total_payment_received,
                    c.status,
                    c.date
                FROM customer_sales c
                LEFT JOIN payment_splits p
                    ON c.sale_id = p.sale_id
                GROUP BY
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    c.status,
                    c.date
                ORDER BY c.date DESC
            """

            cursor.execute(query)

        else:

            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    COALESCE(SUM(p.amount_paid), 0) AS total_payment_received,
                    c.status,
                    c.date
                FROM customer_sales c
                LEFT JOIN payment_splits p
                    ON c.sale_id = p.sale_id
                WHERE c.branch_id = %s
                GROUP BY
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    c.status,
                    c.date
                ORDER BY c.date DESC
            """

            cursor.execute(query, (branch_id,))

        result = cursor.fetchall()

        if result:

            columns = [desc[0] for desc in cursor.description]

            df = pd.DataFrame(result, columns=columns)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No sales records found.")

    ######################Branch-wise Gross Sales###########################
    elif report == "Branch-wise Gross Sales":

        st.subheader("🏢 Branch-wise Gross Sales")

        if branch_id is None:

            query = """
                SELECT
                    b.branch_name,
                    COALESCE(SUM(c.gross_sales), 0) AS total_gross_sales
                FROM branches b
                LEFT JOIN customer_sales c
                    ON b.branch_id = c.branch_id
                GROUP BY b.branch_id, b.branch_name
                ORDER BY total_gross_sales DESC
            """

            cursor.execute(query)

        else:

            query = """
                SELECT
                    b.branch_name,
                    COALESCE(SUM(c.gross_sales), 0) AS total_gross_sales
                FROM branches b
                LEFT JOIN customer_sales c
                    ON b.branch_id = c.branch_id
                WHERE b.branch_id = %s
                GROUP BY b.branch_id, b.branch_name
                ORDER BY total_gross_sales DESC
            """

            cursor.execute(query, (branch_id,))

        result = cursor.fetchall()

        if result:

            columns = [desc[0] for desc in cursor.description]

            df = pd.DataFrame(result, columns=columns)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            # Convert gross sales to Crores for better readability
            df["gross_sales_crore"] = (df["total_gross_sales"].astype(float) / 100000)
            chart_df = df.set_index("branch_name")[["gross_sales_crore"]]

            st.bar_chart(chart_df,horizontal=True)
        else:
            st.info("No branch sales data found.")

    ##########################Sales + Payment Method###############################
    elif report == "Sales + Payment Method":

        st.subheader("💳 Sales + Payment Method")

        if branch_id is None:

            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    p.amount_paid,
                    p.payment_method,
                    p.payment_date,
                    c.status,
                    c.date
                FROM customer_sales c
                JOIN payment_splits p
                    ON c.sale_id = p.sale_id
                ORDER BY c.date DESC
            """

            cursor.execute(query)

        else:

            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    p.amount_paid,
                    p.payment_method,
                    p.payment_date,
                    c.status,
                    c.date
                FROM customer_sales c
                JOIN payment_splits p
                    ON c.sale_id = p.sale_id
                WHERE c.branch_id = %s
                ORDER BY c.date DESC
            """
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result, columns=columns)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No payment records found.")

    ###########################Sales + Payment Method##################################
    elif report == "Sales + Payment Method":
        st.subheader("💳 Sales + Payment Method")
        if branch_id is None:
            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    p.amount_paid,
                    p.payment_method,
                    p.payment_date,
                    c.status,
                    c.date
                FROM customer_sales c
                JOIN payment_splits p
                    ON c.sale_id = p.sale_id
                ORDER BY c.date DESC
            """
            cursor.execute(query)
        else:

            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    p.amount_paid,
                    p.payment_method,
                    p.payment_date,
                    c.status,
                    c.date
                FROM customer_sales c
                JOIN payment_splits p
                    ON c.sale_id = p.sale_id
                WHERE c.branch_id = %s
                ORDER BY c.date DESC
            """
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result, columns=columns)
            st.dataframe(df, use_container_width=True,hide_index=True)
        else:
            st.info("No payment records found.")
    ########################Sales + Branch Admin Name#######################
    elif report == "Sales + Branch Admin Name":
        st.subheader("👤 Sales + Branch Admin Name")
        if branch_id is None:
            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    c.received_amount,
                    c.status,
                    c.date,
                    b.branch_name,
                    b.branch_admin_name
                FROM customer_sales c
                JOIN branches b
                    ON c.branch_id = b.branch_id
                ORDER BY c.date DESC
            """
            cursor.execute(query)
        else:
            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    c.received_amount,
                    c.status,
                    c.date,
                    b.branch_name,
                    b.branch_admin_name
                FROM customer_sales c
                JOIN branches b
                    ON c.branch_id = b.branch_id
                WHERE c.branch_id = %s
                ORDER BY c.date DESC
            """
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result, columns=columns)

            st.dataframe(
                df, use_container_width=True,hide_index=True)
        else:
            st.info("No sales records found.")

    #############################Pending Amount > ₹5,000##############################
    elif report == "Pending Amount > ₹5,000":
        st.subheader("⏳ Pending Amount > ₹5,000")
        if branch_id is None:
            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    c.received_amount,
                    (c.gross_sales - c.received_amount) AS pending_amount,
                    c.status,
                    c.date,
                    b.branch_name
                FROM customer_sales c
                JOIN branches b
                    ON c.branch_id = b.branch_id
                WHERE (c.gross_sales - c.received_amount) > 5000
                ORDER BY pending_amount DESC
            """
            cursor.execute(query)
        else:
            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    c.received_amount,
                    (c.gross_sales - c.received_amount) AS pending_amount,
                    c.status,
                    c.date,
                    b.branch_name
                FROM customer_sales c
                JOIN branches b
                    ON c.branch_id = b.branch_id
                WHERE c.branch_id = %s
                AND (c.gross_sales - c.received_amount) > 5000
                ORDER BY pending_amount DESC
            """
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result, columns=columns)
            st.dataframe(df,use_container_width=True,hide_index=True)
        else:
            st.info("No sales with pending amount above ₹5,000.")
    ############################Top 3 Highest Gross Sales#################################
    elif report == "Top 3 Highest Gross Sales":

        st.subheader("🏆 Top 3 Highest Gross Sales")

        if branch_id is None:

            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    c.received_amount,
                    c.status,
                    c.date,
                    b.branch_name
                FROM customer_sales c
                JOIN branches b
                    ON c.branch_id = b.branch_id
                ORDER BY c.gross_sales DESC
                LIMIT 3
            """
            cursor.execute(query)
        else:

            query = """
                SELECT
                    c.sale_id,
                    c.customer_name,
                    c.product_name,
                    c.gross_sales,
                    c.received_amount,
                    c.status,
                    c.date,
                    b.branch_name
                FROM customer_sales c
                JOIN branches b
                    ON c.branch_id = b.branch_id
                WHERE c.branch_id = %s
                ORDER BY c.gross_sales DESC
                LIMIT 3
            """
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [desc[0] for desc in cursor.description]
            df = pd.DataFrame(result, columns=columns)
            st.dataframe(df,use_container_width=True, hide_index=True)
        else:
            st.info("No sales records found.")
    #########################Highest Gross Sales Branch###########################33
    elif report == "Highest Gross Sales Branch":
        st.subheader("🥇 Highest Gross Sales Branch")
        if branch_id is None:
            query = """
                SELECT
                    b.branch_name,
                    COALESCE(SUM(c.gross_sales), 0) AS total_gross_sales
                FROM branches b
                LEFT JOIN customer_sales c
                    ON b.branch_id = c.branch_id
                GROUP BY b.branch_id, b.branch_name
                ORDER BY total_gross_sales DESC
                LIMIT 1
            """
            cursor.execute(query)
        else:
            query = """
                SELECT
                    b.branch_name,
                    COALESCE(SUM(c.gross_sales), 0) AS total_gross_sales
                FROM branches b
                LEFT JOIN customer_sales c
                    ON b.branch_id = c.branch_id
                WHERE b.branch_id = %s
                GROUP BY b.branch_id, b.branch_name
            """

            cursor.execute(query, (branch_id,))

        result = cursor.fetchone()

        if result:
            branch_name = result[0]
            total_gross_sales = float(result[1])
            st.metric(
                "🏢 Branch",
                branch_name
            )
            st.metric(
                "💰 Total Gross Sales",
                f"₹ {total_gross_sales:,.2f}"
            )
        else:
            st.info("No branch sales data found.")
    #####################Monthly Sales Summary##############################
    elif report == "Monthly Sales Summary":
        st.subheader("📅 Monthly Sales Summary")
        if branch_id is None:
            query = """
                SELECT
                    YEAR(c.date) AS year,
                    MONTH(c.date) AS month,
                    COUNT(*) AS total_sales,
                    COALESCE(SUM(c.gross_sales), 0) AS gross_sales,
                    COALESCE(SUM(c.received_amount), 0) AS received_amount
                FROM customer_sales c
                GROUP BY YEAR(c.date), MONTH(c.date)
                ORDER BY year, month
            """
            cursor.execute(query)
        else:
            query = """
                SELECT
                    YEAR(c.date) AS year,
                    MONTH(c.date) AS month,
                    COUNT(*) AS total_sales,
                    COALESCE(SUM(c.gross_sales), 0) AS gross_sales,
                    COALESCE(SUM(c.received_amount), 0) AS received_amount
                FROM customer_sales c
                WHERE c.branch_id = %s
                GROUP BY YEAR(c.date), MONTH(c.date)
                ORDER BY year, month
            """
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [
                "Year",
                "Month",
                "Total Sales",
                "Gross Sales",
                "Received Amount"
            ]
            df = pd.DataFrame(
                result,
                columns=columns
            )
            # Create readable month name
            df["Month"] = pd.to_datetime(
                df["Month"],
                format="%m").dt.strftime("%B")
            st.dataframe(df, use_container_width=True,hide_index=True)
        else:
            st.info("No monthly sales data found.")
    ###################Payment Method-wise Collection###################
    elif report == "Payment Method-wise Collection":
        st.subheader("💳 Payment Method-wise Collection")
        if branch_id is None:
            query = """
                SELECT
                    p.payment_method,
                    COALESCE(SUM(p.amount_paid), 0) AS total_collection
                FROM payment_splits p
                GROUP BY p.payment_method
                ORDER BY total_collection DESC
            """
            cursor.execute(query)
        else:
            query = """
                SELECT
                    p.payment_method,
                    COALESCE(SUM(p.amount_paid), 0) AS total_collection
                FROM payment_splits p
                JOIN customer_sales c
                    ON p.sale_id = c.sale_id
                WHERE c.branch_id = %s
                GROUP BY p.payment_method
                ORDER BY total_collection DESC
            """
            cursor.execute(query, (branch_id,))
        result = cursor.fetchall()
        if result:
            columns = [
                "Payment Method",
                "Total Collection"
            ]
            df = pd.DataFrame(
                result,
                columns=columns
            )
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True)
            chart_df = df.set_index("Payment Method")
            # Convert collection to Lakhs
            df["collection_lakh"] = (df["Total Collection"].astype(float) / 100000)
            chart_df = df.set_index("Payment Method")[["collection_lakh"]]

            st.bar_chart(
                 chart_df,
                horizontal=True,
                height=250
            )
        else:
            st.info("No payment collection data found.")
    cursor.close()
    conn.close()