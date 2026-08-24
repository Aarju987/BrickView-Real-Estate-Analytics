import streamlit as st
import pandas as pd
import mysql.connector
import matplotlib.pyplot as plt


# CSS

st.markdown("""
<style>

.main-title {
    font-size: 45px;
    font-weight: 700;
    text-align: center;
    margin-bottom: 25px;
    color: #F59E0B;
    font-family: "Poppins";
}
.section-title {
    font-size: 25px;
    font-weight: 700;
    margin-top: 30px;
    margin-bottom: 20px;
    color: #38BDF8;
    font-family: "Vardana";
}
            
.stApp{
     background-color: #0F172A
}

.kpi-box {
    padding: 40px;
    border-radius: 10px;
    background-color: #f5f7fa;
    text-align: center;
}

.kpi-title {
    font-size: 16px;
    font-weight: 100;
}

.kpi-value {
    font-size: 5px;
    font-weight: 50;
}
.stMainBlockContainer {
    max-width: 100% ;
    padding-left: 40px ;
    padding-right: 40px ;
}
.stApp {
    background-color: #0F172A;
}


</style>
""", unsafe_allow_html=True)


# MYSQL CONNECTION

@st.cache_resource
def get_connection():

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="YOUR_MYSQL_PASSWORD",
        database="brickview"
    )

    return conn


try:

    conn = get_connection()

    st.success("MySQL Connected Successfully!   ✅")

except Exception as e:

    st.error(f"MySQL Connection Error: {e}")
    st.stop()


# LOAD LISTINGS

@st.cache_data
def load_listings():

    query = """
    SELECT *
    FROM listings
    """

    return pd.read_sql(query, conn)


listings = load_listings()


# TITLE

st.markdown("""
<div class="main-title">
    🏠 BrickView<br>
    Real Estate Analytics Dashboard
</div>
""", unsafe_allow_html=True)



# FILTERS

st.markdown(
    '<div class="section-title">🔎 FILTERS</div>',
    unsafe_allow_html=True
)


filter_col1, filter_col2, filter_col3, filter_col4, filter_col5 = st.columns(5)


#  CITY 

with filter_col1:

    cities = sorted(
        listings["City"].dropna().unique().tolist()
    )

    selected_city = st.multiselect(
        "City",
        cities
    )


#  PROPERTY TYPE 

with filter_col2:

    property_types = sorted(
        listings["Property_Type"].dropna().unique().tolist()
    )

    selected_property_type = st.multiselect(
        "Property Type",
        property_types
    )


# PRICE 

with filter_col3:

    min_database_price = int(
        listings["Price"].min()
    )

    max_database_price = int(
        listings["Price"].max()
    )

    price_range = st.slider(
        "Price Range",
        min_value=min_database_price,
        max_value=max_database_price,
        value=(min_database_price, max_database_price)
    )


# AGENT

with filter_col4:

    agents = sorted(
        listings["Agent_ID"].dropna().unique().tolist()
    )

    selected_agent = st.multiselect(
        "Agent",
        agents
    )


#  DATE 

with filter_col5:

    date_range = st.date_input(
        "Date Range",
        value=None
    )



# APPLY FILTERS

filtered_listings = listings.copy()


# City filter

if selected_city:

    filtered_listings = filtered_listings[
        filtered_listings["City"].isin(selected_city)
    ]


# Property Type filter

if selected_property_type:

    filtered_listings = filtered_listings[
        filtered_listings["Property_Type"].isin(
            selected_property_type
        )
    ]


# Price filter

filtered_listings = filtered_listings[
    (filtered_listings["Price"] >= price_range[0])
    &
    (filtered_listings["Price"] <= price_range[1])
]


# Agent filter

if selected_agent:

    filtered_listings = filtered_listings[
        filtered_listings["Agent_ID"].isin(selected_agent)
    ]



# SALES DATA

sales_query = """
SELECT
    Listing_ID,
    Date_Sold,
    Days_On_Market,
    Sale_Price
FROM sales
"""

sales = pd.read_sql(
    sales_query,
    conn
)


sales["Date_Sold"] = pd.to_datetime(
    sales["Date_Sold"],
    errors="coerce"
)



# DATE FILTER

if date_range and len(date_range) == 2:

    start_date = pd.to_datetime(
        date_range[0]
    )

    end_date = pd.to_datetime(
        date_range[1]
    )

    selected_listing_ids = filtered_listings[
        "Listing_ID"
    ].tolist()

    sales = sales[
        sales["Listing_ID"].isin(
            selected_listing_ids
        )
    ]

    sales = sales[
        (sales["Sale_Date"] >= start_date)
        &
        (sales["Sale_Date"] <= end_date)
    ]

else:

    selected_listing_ids = filtered_listings[
        "Listing_ID"
    ].tolist()

    sales = sales[
        sales["Listing_ID"].isin(
            selected_listing_ids
        )
    ]



# KPI CALCULATIONS

total_listings = len(
    filtered_listings
)


if not filtered_listings.empty:

    average_price = filtered_listings[
        "Price"
    ].mean()

else:

    average_price = 0


total_sold = sales[
    "Listing_ID"
].nunique()


if not sales.empty:

    average_days = sales[
        "Days_On_Market"
    ].mean()

else:

    average_days = 0



# KPI CARDS

st.markdown(
    '<div class="section-title">📊 KEY PERFORMANCE INDICATORS</div>',
    unsafe_allow_html=True
)


kpi1, kpi2, kpi3, kpi4 = st.columns(4)



with kpi1:

    st.metric(
        "Total Listings",
        f"{total_listings:,}"
    )


with kpi2:

    st.metric(
        "Average Property Price",
        f"₹{average_price:,.0f}"
    )


with kpi3:
    st.metric(
        "Total Sold Properties",
        f"{total_sold:,}"
    )


with kpi4:

    st.metric(
        "Average Days on Market",
        f"{average_days:.1f}"
    )


# PROPERTY LISTINGS MAP

st.markdown(
    '<div class="section-title">📍PROPERTY TYPE DISTRIBUTION</div>',
    unsafe_allow_html=True
)


if not filtered_listings.empty:

    if (
        "Latitude" in filtered_listings.columns
        and
        "Longitude" in filtered_listings.columns
    ):

        map_data = filtered_listings[
            ["Latitude", "Longitude"]
        ].copy()

        map_data["Latitude"] = pd.to_numeric(
            map_data["Latitude"],
            errors="coerce"
        )

        map_data["Longitude"] = pd.to_numeric(
            map_data["Longitude"],
            errors="coerce"
        )

        map_data = map_data.dropna()

        if not map_data.empty:

            map_data = map_data.rename(
                columns={
                    "Latitude": "lat",
                    "Longitude": "lon"
                }
            )

            st.map(
                map_data
            )

        else:

            st.info(
                "No valid location data available."
            )

    else:

        st.info(
            "Latitude / Longitude columns are not available."
        )

else:

    st.info(
        "No properties match the selected filters."
    )


# CHART 1
# AVERAGE PRICE BY PROPERTY TYPE

st.markdown(
    '<div class="section-title">📊 AVERAGE PRICE BY PROPERTY TYPE </div>',
    unsafe_allow_html=True
)


if not filtered_listings.empty:

    property_price_chart = (
        filtered_listings
        .groupby("Property_Type")["Price"]
        .mean()
        .sort_values(
            ascending=False
        )
    )

    st.bar_chart(
        property_price_chart
    )

else:

    st.info(
        "No data available."
    )



# TWO COLUMN CHARTS

chart_col1, chart_col2 = st.columns(2)



# PROPERTY TYPE DISTRIBUTION


with chart_col1:

    st.subheader(
        "PROPERTY TYPE DISTRIBUTION"
    )

    if not filtered_listings.empty:

        distribution = (
            filtered_listings[
                "Property_Type"
            ]
            .value_counts()
        )

        fig, ax = plt.subplots()

        ax.pie(
            distribution.values,
            labels=distribution.index,
            autopct="%1.1f%%"
        )

        ax.set_title(
            "Property Type Distribution"
        )

        st.pyplot(fig)

    else:

        st.info(
            "No data available."
        )



# FASTEST SELLING PROPERTY TYPE


with chart_col2:

    st.subheader(
        "WHICH PROPERTY TYPES SELL THE FATEST?"
    )

    if not filtered_listings.empty:

        fastest = (
            sales
            .merge(
                filtered_listings[
                    [
                        "Listing_ID",
                        "Property_Type"
                    ]
                ],
                on="Listing_ID",
                how="inner"
            )
            .groupby(
                "Property_Type"
            )["Days_On_Market"]
            .mean()
            .sort_values()
        )

        if not fastest.empty:

            st.bar_chart(
                fastest
            )

            st.caption(
                "Lower average days = faster selling"
            )

        else:

            st.info(
                "No sales data available."
            )

    else:

        st.info(
            "No data available."
        )



# SALES & MARKET TRENDS

st.markdown(
    '<div class="section-title">📈SALESS BY AGENT</div>',
    unsafe_allow_html=True
)


# MONTHLY SALES TREND

st.subheader(
    "Monthly Sales Trend"
)


if not sales.empty:

    monthly_sales = (
        sales
        .dropna(subset=["Date_Sold"])
        .assign(
            Month=lambda x:
            x["Date_Sold"].dt.to_period("M").astype(str)
        )
        .groupby("Month")
        .size()
        .reset_index(
            name="Sales"
        )
    )

    if not monthly_sales.empty:

        monthly_sales = monthly_sales.set_index(
            "Month"
        )

        st.line_chart(
            monthly_sales["Sales"]
        )

    else:

        st.info(
            "No monthly sales data available."
        )

else:

    st.info(
        "No sales data available."
    )


# SALES BY AGENT

st.subheader(
    "Sales by Agent"
)

sales_with_agent = sales.merge(
    listings[["Listing_ID", "Agent_ID"]],
    on="Listing_ID",
    how="left"
)
if not sales.empty:

    agent_sales = (
        sales_with_agent.groupby("Agent_ID")
        .size()
        .sort_values(
            ascending=False
        )
    )

    if not agent_sales.empty:

        st.bar_chart(
            agent_sales
        )

else:

    st.info(
        "No sales data available."
    )


# PROPERTY DATA TABLE

st.markdown(
    '<div class="section-title">📋 PROPERTY LISTINGS</div>',
    unsafe_allow_html=True
)


st.dataframe(
    filtered_listings,
    use_container_width=True,
    hide_index=True
)



# CRUD OPERATIONS

st.markdown(
    '<div class="section-title">🛠️ CRUD OPERATIONS</div>',
    unsafe_allow_html=True
)


crud_table = st.selectbox(
    "Select Database Table",
    [
        "listings",
        "property_attributes",
        "sales",
        "buyers",
        "agents"
    ]
)


view_tab, add_tab, update_tab, delete_tab = st.tabs(
    [
        "📋 VIEW",
        "➕ ADD",
        "✏️ UPDATE",
        "🗑️ DELETE"
    ]
)



# VIEW


with view_tab:

    crud_data = pd.read_sql(
        f"SELECT * FROM `{crud_table}` LIMIT 100",
        conn
    )

    st.dataframe(
        crud_data,
        use_container_width=True,
        hide_index=True
    )


# TABLE INFORMATION

columns_info = pd.read_sql(
    f"SHOW COLUMNS FROM `{crud_table}`",
    conn
)

columns = columns_info[
    "Field"
].tolist()


primary_key_result = pd.read_sql(
    f"""
    SHOW KEYS
    FROM `{crud_table}`
    WHERE Key_name = 'PRIMARY'
    """,
    conn
)


if not primary_key_result.empty:

    primary_key = primary_key_result[
        "Column_name"
    ].iloc[0]

else:

    primary_key = columns[0]


# ADD RECORD


with add_tab:

    st.subheader(
        f"Add New Record - {crud_table}"
    )

    add_values = {}

    for column in columns:

        add_values[column] = st.text_input(
            column,
            key=f"add_{crud_table}_{column}"
        )


    if st.button(
        "Add Record",
        key=f"add_button_{crud_table}"
    ):

        entered_columns = []
        entered_values = []

        for column in columns:

            if add_values[column] != "":

                entered_columns.append(
                    column
                )

                entered_values.append(
                    add_values[column]
                )


        if entered_columns:

            column_names = ", ".join(
                f"`{column}`"
                for column in entered_columns
            )

            placeholders = ", ".join(
                ["%s"] * len(
                    entered_values
                )
            )

            insert_query = f"""
            INSERT INTO `{crud_table}`
            ({column_names})
            VALUES ({placeholders})
            """

            cursor = conn.cursor()

            try:

                cursor.execute(
                    insert_query,
                    entered_values
                )

                conn.commit()

                st.success(
                    "Record added successfully! ✅"
                )

            except Exception as e:

                conn.rollback()

                st.error(
                    str(e)
                )

            finally:

                cursor.close()

        else:

            st.warning(
                "Enter at least one value."
            )



# UPDATE RECORD

with update_tab:

    st.subheader(
        f"Update Record - {crud_table}"
    )

    update_id = st.text_input(
        f"Enter {primary_key}",
        key=f"update_id_{crud_table}"
    )


    if st.button(
        "Find Record",
        key=f"find_{crud_table}"
    ):

        if update_id:

            record = pd.read_sql(
                f"""
                SELECT *
                FROM `{crud_table}`
                WHERE `{primary_key}` = %s
                """,
                conn,
                params=[update_id]
            )


            if record.empty:

                st.warning(
                    "Record not found."
                )

            else:

                st.session_state[
                    f"record_{crud_table}"
                ] = record.iloc[
                    0
                ].to_dict()


    record_key = (
        f"record_{crud_table}"
    )


    if record_key in st.session_state:

        updated_values = {}

        for column in columns:

            if column != primary_key:

                updated_values[column] = st.text_input(
                    column,
                    value=str(
                        st.session_state[
                            record_key
                        ][column]
                    ),
                    key=f"edit_{crud_table}_{column}"
                )


        if st.button(
            "Update Record",
            key=f"update_button_{crud_table}"
        ):

            set_values = []
            query_values = []

            for column in updated_values:

                set_values.append(
                    f"`{column}` = %s"
                )

                query_values.append(
                    updated_values[column]
                )


            query_values.append(
                update_id
            )


            update_query = f"""
            UPDATE `{crud_table}`
            SET {", ".join(set_values)}
            WHERE `{primary_key}` = %s
            """


            cursor = conn.cursor()

            try:

                cursor.execute(
                    update_query,
                    query_values
                )

                conn.commit()

                st.success(
                    "Record updated successfully! ✅"
                )

                del st.session_state[
                    record_key
                ]

            except Exception as e:

                conn.rollback()

                st.error(
                    str(e)
                )

            finally:

                cursor.close()


# DELETE RECORD

with delete_tab:

    st.subheader(
        f"Delete Record - {crud_table}"
    )

    delete_id = st.text_input(
        f"Enter {primary_key} to delete",
        key=f"delete_id_{crud_table}"
    )


    if st.button(
        "Delete Record",
        key=f"delete_button_{crud_table}"
    ):

        if delete_id:

            cursor = conn.cursor()

            try:

                cursor.execute(
                    f"""
                    DELETE FROM `{crud_table}`
                    WHERE `{primary_key}` = %s
                    """,
                    [delete_id]
                )

                conn.commit()


                if cursor.rowcount > 0:

                    st.success(
                        "Record deleted successfully! ✅"
                    )

                else:

                    st.warning(
                        "Record not found."
                    )

            except Exception as e:

                conn.rollback()

                st.error(
                    str(e)
                )

            finally:

                cursor.close()



# SQL QUERY ANALYSIS

st.markdown(
    '<div class="section-title">🔎 SQL QUERY ANALYSIS</div>',
    unsafe_allow_html=True
)


queries = {

    "1. What is the average listing price by city?":
    """
    SELECT
    City,
    AVG(Price) AS average_listing_price
    FROM listings
    GROUP BY City;
    """,

    "2. What is the average price per square foot by?":
    """
    SELECT
    Property_Type,
    AVG(Price / sqft) AS avg_price_per_sqft
    FROM listings
    GROUP BY Property_Type;
    """,

    "3. How does furnishing status impact property prices?":
    """
    SELECT
    pa.Furnishing_Status,
    AVG(l.Price) AS average_price
    FROM listings l
    JOIN property_attributes pa
    ON l.Listing_ID = pa.Listing_ID
    GROUP BY pa.Furnishing_Status
    ORDER BY average_price DESC;
     """,

    "4.  Do properties closer to metro stations command higher prices?":
     """
    SELECT
    pa.Metro_Distance_Km,
    AVG(l.Price) AS average_price
    FROM listings l
    JOIN property_attributes pa
    ON l.Listing_ID = pa.Listing_ID
    GROUP BY pa.Metro_Distance_Km
    ORDER BY pa.Metro_Distance_Km;
     """,

    "5. Are rented properties priced differently from non-rented ones?":
    """ 
    SELECT
    pa.Is_Rented,
    AVG(l.Price) AS average_price
    FROM listings l
    JOIN property_attributes pa
    ON l.Listing_ID = pa.Listing_ID
    GROUP BY pa.Is_Rented;
    """,

    "6. How do bedrooms and bathrooms affect pricing?":
    """
    SELECT
    pa.Bedrooms,
    pa.Bathrooms,
    AVG(l.Price) AS average_price
    FROM listings l
    JOIN property_attributes pa
    ON l.Listing_ID = pa.Listing_ID
    GROUP BY pa.Bedrooms, pa.Bathrooms
    ORDER BY pa.Bedrooms, pa.Bathrooms;
    """,
    "7. Do properties with parking and power backup sell at higher prices?":
    """
    SELECT
    pa.Parking_Available,
    pa.Power_Backup,
    AVG(l.Price) AS average_price
    FROM listings l
    JOIN property_attributes pa
    ON l.Listing_ID = pa.Listing_ID
    GROUP BY pa.Parking_Available, pa.Power_Backup
    ORDER BY average_price DESC;
    """,

    "8. How does year built influence listing price?":
    """
    SELECT
    pa.Year_Built,
    AVG(l.Price) AS average_price
    FROM listings l
    JOIN property_attributes pa
    ON l.Listing_ID = pa.Listing_ID
    GROUP BY pa.Year_Built
    ORDER BY pa.Year_Built;
    """,

    "9. Which cities have the highest average property prices?":
    """
    SELECT
    City,
    AVG(Price) AS average_price
    FROM listings
    GROUP BY City
    ORDER BY average_price DESC;
    """,

    "10. How are properties distributed across price buckets?":
    """
    SELECT
    CASE
        WHEN Price < 1000000 THEN 'Below 1M'
        WHEN Price < 2000000 THEN '1M - 2M'
        WHEN Price < 3000000 THEN '2M - 3M'
        WHEN Price < 4000000 THEN '3M - 4M'
        ELSE '4M+'
    END AS price_bucket,
    COUNT(*) AS property_count
    FROM listings
    GROUP BY price_bucket
    ORDER BY property_count DESC;
    """,

    "11.What is the average days on market by city?":
    """
    SELECT
    City,
    AVG(Days_on_Market) AS average_days_on_market
    FROM listings
    GROUP BY City
    ORDER BY average_days_on_market DESC;
    DESCRIBE listings;
    DESCRIBE sales;
    SELECT
    l.City,
    AVG(s.Days_on_Market) AS average_days_on_market
    FROM listings l
    JOIN sales s
    ON l.Listing_ID = s.Listing_ID
    GROUP BY l.City
    ORDER BY average_days_on_market DESC;
    """,

    "12. Which property types sell the fastest?":
    """
    SELECT
    l.Property_Type,
    AVG(s.Days_on_Market) AS average_days_on_market
    FROM listings l
    JOIN sales s
    ON l.Listing_ID = s.Listing_ID
    GROUP BY l.Property_Type
    ORDER BY average_days_on_market ASC;
    """,

    "13. What percentage of properties are sold above listing price?":
    """
    SELECT
    COUNT(CASE WHEN s.Sale_Price > l.Price THEN 1 END) * 100.0
    / COUNT(*) AS percentage_above_listing_price
    FROM listings l
    JOIN sales s
    ON l.Listing_ID = s.Listing_ID;
    """,

    "14. What is the sale-to-list price ratio by city?":
    """
    SELECT
    l.City,
    AVG(s.Sale_Price / l.Price) AS sale_to_list_ratio
    FROM listings l
    JOIN sales s
    ON l.Listing_ID = s.Listing_ID
    GROUP BY l.City
    ORDER BY sale_to_list_ratio DESC;
    """,

    "15. Which listings took more than 90 days to sell?":
    """
    SELECT
    Listing_ID,
    Days_on_Market
    FROM sales
    WHERE Days_on_Market > 90
    ORDER BY Days_on_Market DESC;
    """,

    "16. How does metro distance affect time on market?":
    """
    SELECT
    pa.Metro_Distance_Km,
    AVG(s.Days_on_Market) AS average_days_on_market
    FROM property_attributes pa
    JOIN sales s
    ON pa.Listing_ID = s.Listing_ID
    GROUP BY pa.Metro_Distance_Km
    ORDER BY pa.Metro_Distance_Km;
    """,

    "17. What is the monthly sales trend?":
    """
    SELECT
    DATE_FORMAT(Date_Sold, '%Y-%m') AS sale_month,
    COUNT(*) AS total_sales
    FROM sales
    GROUP BY sale_month
    ORDER BY sale_month;
    """,

    "18. Which properties are currently unsold?":
    """
    SELECT
    l.Listing_ID,
    l.City,
    l.Property_Type,
    l.Price
    FROM listings l
    LEFT JOIN sales s
    ON l.Listing_ID = s.Listing_ID
    WHERE s.Listing_ID IS NULL;
    """,

    "19. Which agents have closed the most sales?":
    """
    SELECT
    l.Agent_ID,
    COUNT(s.Listing_ID) AS total_sales
    FROM listings l
    JOIN sales s
    ON l.Listing_ID = s.Listing_ID
    GROUP BY l.Agent_ID
    ORDER BY total_sales DESC;
    """,

    "20. Who are the top agents by total sales revenue?":
    """
    SELECT
    l.Agent_ID,
    SUM(s.Sale_Price) AS total_sales_revenue
    FROM listings l
    JOIN sales s
    ON l.Listing_ID = s.Listing_ID
    GROUP BY l.Agent_ID
    ORDER BY total_sales_revenue DESC;
    """,

    "21. Which agents close deals fastest?":
    """
    SELECT
    l.Agent_ID,
    AVG(s.Days_on_Market) AS average_days_to_close
    FROM listings l
    JOIN sales s
    ON l.Listing_ID = s.Listing_ID
    GROUP BY l.Agent_ID
    ORDER BY average_days_to_close ASC;
    """,

    "22. Does experience correlate with deals closed?":
    """
    SELECT
    experience_years,
    deals_closed
    FROM agents
    ORDER BY experience_years;
    """,

    "23. Do agents with higher ratings close deals faster?":
    """
    SELECT
    a.Agent_ID,
    a.rating,
    AVG(s.Days_on_Market) AS average_days_to_close
    FROM agents a
    JOIN listings l
    ON a.Agent_ID = l.Agent_ID
    JOIN sales s
    ON l.Listing_ID = s.Listing_ID
    GROUP BY a.Agent_ID, a.rating
    ORDER BY a.rating DESC;
    """,

    "24. What is the average commission earned by each agent?":
    """
SELECT
    a.Agent_ID,
    AVG(s.Sale_Price * a.commission_rate / 100) AS average_commission_earned
FROM agents a
JOIN listings l
    ON a.Agent_ID = l.Agent_ID
JOIN sales s
    ON l.Listing_ID = s.Listing_ID
GROUP BY a.Agent_ID
ORDER BY average_commission_earned DESC;
""",

   "25. Which agents currently have the most active listings?":
   """
SELECT
    l.Agent_ID,
    COUNT(l.Listing_ID) AS active_listings
FROM listings l
LEFT JOIN sales s
    ON l.Listing_ID = s.Listing_ID
WHERE s.Listing_ID IS NULL
GROUP BY l.Agent_ID
ORDER BY active_listings DESC;
""",

  "26. What percentage of buyers are investors vs end users?":
  """
SELECT
    Buyer_Type,
    COUNT(*) * 100.0 / (SELECT COUNT(*) FROM buyers) AS percentage
FROM buyers
GROUP BY Buyer_Type;
""",
   "27. Which cities have the highest loan uptake rate?":
   """
DESCRIBE buyers;
SELECT
    l.City,
    COUNT(CASE WHEN b.loan_taken = 1 THEN 1 END) * 100.0
        / COUNT(*) AS loan_uptake_rate
FROM buyers b
JOIN sales s
    ON b.sale_id = s.Listing_ID
JOIN listings l
    ON s.Listing_ID = l.Listing_ID
GROUP BY l.City
ORDER BY loan_uptake_rate DESC;
""",
   "28. What is the average loan amount by buyer type?":
   """
SELECT
    buyer_type,
    AVG(loan_amount) AS average_loan_amount
FROM buyers
WHERE loan_taken = 1
GROUP BY buyer_type
ORDER BY average_loan_amount DESC;
""",
    "29. Which payment mode is most commonly used?":
    """
SELECT
    payment_mode,
    COUNT(*) AS total_transactions
FROM buyers
GROUP BY payment_mode
ORDER BY total_transactions DESC;
""",
   "30. Do loan-backed purchases take longer to close?":
   """
SELECT
    b.loan_taken,
    AVG(s.Days_on_Market) AS average_days_to_close
FROM buyers b
JOIN sales s
    ON b.sale_id = s.Listing_ID
GROUP BY b.loan_taken
ORDER BY average_days_to_close DESC;
""",

}


selected_query = st.selectbox(
    "Select SQL Query",
    list(queries.keys())
)


st.code(
    queries[selected_query],
    language="sql"
)


if st.button(
    "Run Selected Query"
):

    try:

        query_output = pd.read_sql(
            queries[selected_query],
            conn
        )

        st.dataframe(
            query_output,
            use_container_width=True,
            hide_index=True
        )

    except Exception as e:

        st.error(
            f"Query Error: {e}"
        )
