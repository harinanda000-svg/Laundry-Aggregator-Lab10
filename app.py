
import streamlit as st
import sqlite3
import mysql.connector
import pandas as pd
from pathlib import Path


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Laundry Aggregator",
    page_icon="🧺",
    layout="wide"
)

DB_PATH = Path(__file__).resolve().parent / "laundry.db"

st.title("🧺 Laundry Aggregator")
st.subheader("Customer Management System")

st.write(
    "Manage customer information using SQLite and MySQL databases."
)


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def connect_db(db_type, password=None):

    if db_type == "SQLite":

        if not DB_PATH.exists():
            raise FileNotFoundError("laundry.db file not found.")

        return sqlite3.connect(DB_PATH)

    elif db_type == "MySQL":

        if not password:
            raise ValueError("Please enter your MySQL password.")

        return mysql.connector.connect(
            host="localhost",
            user="root",
            password=password,
            database="laundry_db"
        )

    else:
        raise ValueError("Invalid database selected.")


# ==========================================
# 3. VIEW ALL CUSTOMERS
# ==========================================

def get_customers(db_type, password=None):

    conn = None
    cursor = None

    try:

        conn = connect_db(db_type, password)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM customers")

        records = cursor.fetchall()

        columns = [
            description[0]
            for description in cursor.description
        ]

        return columns, records

    finally:

        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


# ==========================================
# 4. ADD CUSTOMER
# ==========================================

def add_customer(
    db_type, name, phone, email, address, password=None
):

    conn = None
    cursor = None

    try:

        conn = connect_db(db_type, password)
        cursor = conn.cursor()

        if db_type == "SQLite":

            query = """
                INSERT INTO customers
                (name, phone, email, address)
                VALUES (?, ?, ?, ?)
            """

        else:

            query = """
                INSERT INTO customers
                (name, phone, email, address)
                VALUES (%s, %s, %s, %s)
            """

        cursor.execute(
            query,
            (name, phone, email, address)
        )

        conn.commit()

    except Exception:

        if conn is not None:
            conn.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


# ==========================================
# 5. SEARCH CUSTOMER
# ==========================================

def search_customer(db_type, customer_id, password=None):

    conn = None
    cursor = None

    try:

        conn = connect_db(db_type, password)
        cursor = conn.cursor()

        if db_type == "SQLite":

            query = """
                SELECT * FROM customers
                WHERE customer_id = ?
            """

        else:

            query = """
                SELECT * FROM customers
                WHERE customer_id = %s
            """

        cursor.execute(query, (customer_id,))

        record = cursor.fetchone()

        columns = [
            description[0]
            for description in cursor.description
        ]

        return columns, record

    finally:

        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


# ==========================================
# 6. UPDATE CUSTOMER
# ==========================================

def update_customer(
    db_type,
    customer_id,
    name,
    phone,
    email,
    address,
    password=None
):

    conn = None
    cursor = None

    try:

        conn = connect_db(db_type, password)
        cursor = conn.cursor()

        if db_type == "SQLite":

            query = """
                UPDATE customers
                SET name = ?, phone = ?, email = ?, address = ?
                WHERE customer_id = ?
            """

        else:

            query = """
                UPDATE customers
                SET name = %s, phone = %s, email = %s, address = %s
                WHERE customer_id = %s
            """

        cursor.execute(
            query,
            (name, phone, email, address, customer_id)
        )

        rows_updated = cursor.rowcount

        conn.commit()

        return rows_updated

    except Exception:

        if conn is not None:
            conn.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


# ==========================================
# 7. DELETE CUSTOMER
# ==========================================

def delete_customer(db_type, customer_id, password=None):

    conn = None
    cursor = None

    try:

        conn = connect_db(db_type, password)
        cursor = conn.cursor()

        if db_type == "SQLite":

            query = """
                DELETE FROM customers
                WHERE customer_id = ?
            """

        else:

            query = """
                DELETE FROM customers
                WHERE customer_id = %s
            """

        cursor.execute(query, (customer_id,))

        rows_deleted = cursor.rowcount

        conn.commit()

        return rows_deleted

    except Exception:

        if conn is not None:
            conn.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()


# ==========================================
# 8. SIDEBAR DATABASE SETTINGS
# ==========================================

st.sidebar.title("🧺 Laundry Aggregator")
st.sidebar.subheader("Database Settings")

db_type = st.sidebar.selectbox(
    "Select Database",
    ["SQLite", "MySQL"]
)

password = None

if db_type == "MySQL":

    password = st.sidebar.text_input(
        "Enter MySQL Password",
        type="password"
    )


# ==========================================
# 9. TEST DATABASE CONNECTION
# ==========================================

if st.sidebar.button("Test Connection"):

    conn = None

    try:

        conn = connect_db(db_type, password)

        st.sidebar.success(
            f"{db_type} connected successfully!"
        )

    except Exception as e:

        st.sidebar.error(
            f"Connection failed: {e}"
        )

    finally:

        if conn is not None:
            conn.close()


# ==========================================
# 10. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.divider()

st.sidebar.subheader("Customer Management")

menu = st.sidebar.radio(
    "Navigate to",
    [
        "Dashboard",
        "Add Customer",
        "View Customers",
        "Search Customer",
        "Update Customer",
        "Delete Customer"
    ]
)


# ==========================================
# 11. PASSWORD VALIDATION
# ==========================================

def check_database_password():

    if db_type == "MySQL" and not password:

        st.warning(
            "Please enter your MySQL password in the sidebar."
        )

        return False

    return True


# ==========================================
# 12. DASHBOARD
# ==========================================

if menu == "Dashboard":

    st.header("📊 Customer Management Dashboard")

    st.write(
        "Monitor customer information in your Laundry Aggregator system."
    )

    st.info(
        f"Currently selected database: {db_type}"
    )

    if check_database_password():

        try:

            columns, records = get_customers(
                db_type,
                password
            )

            df = pd.DataFrame(
                records,
                columns=columns
            )

            total_customers = len(df)

            # KPI CARDS

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    label="Total Customers",
                    value=total_customers
                )

            with col2:

                st.metric(
                    label="Selected Database",
                    value=db_type
                )

            with col3:

                st.metric(
                    label="Available Features",
                    value=5
                )

            st.divider()

            # CUSTOMER OVERVIEW

            st.subheader("👥 Customer Overview")

            if not df.empty:

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

                # ADDRESS DISTRIBUTION CHART

                st.subheader("📍 Customers by Address")

                address_counts = (
                    df["address"]
                    .fillna("Not specified")
                    .value_counts()
                    .reset_index()
                )

                address_counts.columns = [
                    "Address",
                    "Number of Customers"
                ]

                st.bar_chart(
                    address_counts.set_index("Address")
                )

            else:

                st.info(
                    "No customer records available yet."
                )

        except Exception as e:

            st.error(
                f"Dashboard error: {e}"
            )

    st.divider()

    st.subheader("⚙️ Available Operations")

    st.markdown("""
    - ➕ Add new customers
    - 👥 View all customer records
    - 🔍 Search customers using Customer ID
    - ✏️ Update existing customer information
    - 🗑️ Delete customer records
    """)


# ==========================================
# 13. ADD CUSTOMER
# ==========================================

elif menu == "Add Customer":

    st.header("➕ Add New Customer")

    with st.form("add_customer_form"):

        name = st.text_input("Customer Name")

        phone = st.text_input("Phone Number")

        email = st.text_input("Email Address")

        address = st.text_area("Customer Address")

        submit = st.form_submit_button("Add Customer")

        if submit:

            if not all([
                name.strip(),
                phone.strip(),
                email.strip(),
                address.strip()
            ]):

                st.warning("Please fill in all fields.")

            elif check_database_password():

                try:

                    add_customer(
                        db_type,
                        name.strip(),
                        phone.strip(),
                        email.strip(),
                        address.strip(),
                        password
                    )

                    st.success(
                        "Customer added successfully!"
                    )

                except Exception as e:

                    st.error(
                        f"Error adding customer: {e}"
                    )


# ==========================================
# 14. VIEW CUSTOMERS
# ==========================================

elif menu == "View Customers":

    st.header("👥 Customer Records")

    if st.button("View All Customers"):

        if check_database_password():

            try:

                columns, records = get_customers(
                    db_type,
                    password
                )

                if records:

                    df = pd.DataFrame(
                        records,
                        columns=columns
                    )

                    st.success(
                        "Customer records retrieved successfully!"
                    )

                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info("No customer records found.")

            except Exception as e:

                st.error(
                    f"Error retrieving records: {e}"
                )


# ==========================================
# 15. SEARCH CUSTOMER
# ==========================================

elif menu == "Search Customer":

    st.header("🔍 Search Customer")

    with st.form("search_customer_form"):

        search_id = st.number_input(
            "Enter Customer ID to Search",
            min_value=1,
            step=1
        )

        submit_search = st.form_submit_button(
            "Search Customer"
        )

        if submit_search:

            if check_database_password():

                try:

                    columns, record = search_customer(
                        db_type,
                        search_id,
                        password
                    )

                    if record:

                        df = pd.DataFrame(
                            [record],
                            columns=columns
                        )

                        st.success("Customer found!")

                        st.dataframe(
                            df,
                            use_container_width=True,
                            hide_index=True
                        )

                    else:

                        st.warning("Customer not found.")

                except Exception as e:

                    st.error(
                        f"Search error: {e}"
                    )


# ==========================================
# 16. UPDATE CUSTOMER
# ==========================================

elif menu == "Update Customer":

    st.header("✏️ Update Customer")

    with st.form("update_customer_form"):

        update_id = st.number_input(
            "Enter Customer ID to Update",
            min_value=1,
            step=1
        )

        new_name = st.text_input("New Customer Name")

        new_phone = st.text_input("New Phone Number")

        new_email = st.text_input("New Email Address")

        new_address = st.text_area("New Customer Address")

        submit_update = st.form_submit_button(
            "Update Customer"
        )

        if submit_update:

            if not all([
                new_name.strip(),
                new_phone.strip(),
                new_email.strip(),
                new_address.strip()
            ]):

                st.warning("Please fill in all fields.")

            elif check_database_password():

                try:

                    rows_updated = update_customer(
                        db_type,
                        update_id,
                        new_name.strip(),
                        new_phone.strip(),
                        new_email.strip(),
                        new_address.strip(),
                        password
                    )

                    if rows_updated > 0:

                        st.success(
                            "Customer updated successfully!"
                        )

                    else:

                        st.warning("Customer ID not found.")

                except Exception as e:

                    st.error(
                        f"Update error: {e}"
                    )


# ==========================================
# 17. DELETE CUSTOMER
# ==========================================

elif menu == "Delete Customer":

    st.header("🗑️ Delete Customer")

    with st.form("delete_customer_form"):

        delete_id = st.number_input(
            "Enter Customer ID to Delete",
            min_value=1,
            step=1
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this customer."
        )

        submit_delete = st.form_submit_button(
            "Delete Customer"
        )

        if submit_delete:

            if not confirm_delete:

                st.warning(
                    "Please confirm before deleting."
                )

            elif check_database_password():

                try:

                    rows_deleted = delete_customer(
                        db_type,
                        delete_id,
                        password
                    )

                    if rows_deleted > 0:

                        st.success(
                            "Customer deleted successfully!"
                        )

                    else:

                        st.warning("Customer ID not found.")

                except Exception as e:

                    st.error(
                        f"Delete error: {e}"
                    )
