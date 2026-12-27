
import streamlit as st
import pandas as pd
from pathlib import Path
import plotly.express as px

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="NYC Taxi Analytics Dashboard",
    page_icon="🚕",
    layout="wide"
)

st.title("🚕 NYC Taxi Analytics Dashboard")
st.markdown(
    "Airport Traffic Congestion and Ride-Hailing Peak Demand Prediction"
)

# ==========================================
# DATA FILES
# ==========================================

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

FILES = {
    "daily": "daily_demand.csv",
    "hourly": "hourly_demand.csv",
    "period": "period_comparison.csv",
    "pickup": "top_pickup_zones.csv",
    "dropoff": "top_dropoff_zones.csv"
}


def load_csv(filename):

    # Look inside data folder first, then dashboard folder
    path = DATA_DIR / filename

    if not path.exists():
        path = BASE_DIR / filename

    if not path.exists():
        st.error(f"File not found: {filename}")
        return pd.DataFrame()

    df = pd.read_csv(path)

    # Standardize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    return df


daily = load_csv(FILES["daily"])
hourly = load_csv(FILES["hourly"])
period = load_csv(FILES["period"])
pickup = load_csv(FILES["pickup"])
dropoff = load_csv(FILES["dropoff"])


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def find_col(df, candidates):

    if df.empty:
        return None

    for candidate in candidates:
        candidate = candidate.lower().replace(" ", "_")

        if candidate in df.columns:
            return candidate

    return None


def show_bar(df, x_col, y_col, title):

    if df.empty or not x_col or not y_col:
        st.warning(f"Could not find the required columns for {title}.")
        return

    chart_df = df[[x_col, y_col]].copy()
    chart_df[y_col] = pd.to_numeric(
        chart_df[y_col], errors="coerce"
    )
    chart_df = chart_df.dropna()

    if chart_df.empty:
        st.warning(f"No valid data available for {title}.")
        return

    fig = px.bar(
        chart_df,
        x=x_col,
        y=y_col,
        title=title,
        labels={
            x_col: x_col.replace("_", " ").title(),
            y_col: y_col.replace("_", " ").title()
        }
    )

    st.plotly_chart(fig, use_container_width=True)


def show_line(df, x_col, y_col, title):

    if df.empty or not x_col or not y_col:
        st.warning(f"Could not find the required columns for {title}.")
        return

    chart_df = df[[x_col, y_col]].copy()
    chart_df[y_col] = pd.to_numeric(
        chart_df[y_col], errors="coerce"
    )
    chart_df = chart_df.dropna()

    if chart_df.empty:
        st.warning(f"No valid data available for {title}.")
        return

    fig = px.line(
        chart_df,
        x=x_col,
        y=y_col,
        markers=True,
        title=title,
        labels={
            x_col: x_col.replace("_", " ").title(),
            y_col: y_col.replace("_", " ").title()
        }
    )

    st.plotly_chart(fig, use_container_width=True)


def show_table(df, title):

    st.subheader(title)

    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No data available.")


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("Dashboard Navigation")

section = st.sidebar.radio(
    "Select Analysis",
    [
        "Overview",
        "Hourly Demand",
        "Daily Demand",
        "Pickup Zones",
        "Dropoff Zones",
        "Period Comparison",
        "Data Preview"
    ]
)


# ==========================================
# OVERVIEW
# ==========================================

if section == "Overview":

    st.header("Project Overview")

    st.write(
        "This dashboard analyzes NYC Yellow Taxi trip data "
        "to understand demand patterns, popular pickup and "
        "dropoff zones, and peak travel periods."
    )

    trips_col = find_col(
        hourly,
        ["trips", "total_trips", "trip_count"]
    )

    total_trips = None

    if trips_col:
        total_trips = pd.to_numeric(
            hourly[trips_col], errors="coerce"
        ).sum()

    col1, col2 = st.columns(2)

    with col1:
        if total_trips is not None:
            st.metric(
                "Total Trips",
                f"{total_trips:,.0f}"
            )
        else:
            st.metric("Total Trips", "N/A")

    with col2:
        st.metric(
            "Top Pickup Zones",
            len(pickup) if not pickup.empty else "N/A"
        )

    st.divider()

    if not pickup.empty:
        show_table(
            pickup.head(10),
            "Top 10 Pickup Congestion Zones"
        )

    st.subheader("Project Objectives")

    st.markdown("""
    - Analyze hourly and daily taxi demand.
    - Identify peak demand periods.
    - Identify the busiest pickup zones.
    - Analyze popular dropoff zones.
    - Compare demand across different periods.
    - Support transportation planning and ride-hailing decisions.
    """)


# ==========================================
# HOURLY DEMAND
# ==========================================

elif section == "Hourly Demand":

    st.header("Hourly Demand Analysis")

    if hourly.empty:
        st.error("Hourly demand data could not be loaded.")

    else:

        hour_col = find_col(
            hourly,
            ["pickup_hour", "hour", "pickuphour"]
        )

        trips_col = find_col(
            hourly,
            ["trips", "total_trips", "trip_count"]
        )

        duration_col = find_col(
            hourly,
            ["avg_duration_min", "average_duration_min",
             "average_duration_minutes"]
        )

        fare_col = find_col(
            hourly,
            ["avg_fare", "average_fare"]
        )

        if hour_col:
            hourly[hour_col] = pd.to_numeric(
                hourly[hour_col], errors="coerce"
            )

        st.subheader("Trips by Pickup Hour")
        show_bar(
            hourly,
            hour_col,
            trips_col,
            "Taxi Trips by Hour"
        )

        st.subheader("Average Duration by Hour")
        show_line(
            hourly,
            hour_col,
            duration_col,
            "Average Trip Duration by Hour"
        )

        st.subheader("Average Fare by Hour")
        show_line(
            hourly,
            hour_col,
            fare_col,
            "Average Fare by Hour"
        )

        show_table(hourly, "Hourly Demand Data")


# ==========================================
# DAILY DEMAND
# ==========================================

elif section == "Daily Demand":

    st.header("Daily Demand Analysis")

    if daily.empty:
        st.error("Daily demand data could not be loaded.")

    else:

        day_col = find_col(
            daily,
            [
                "pickup_date",
                "date",
                "day",
                "day_of_week",
                "weekday"
            ]
        )

        trips_col = find_col(
            daily,
            ["trips", "total_trips", "trip_count"]
        )

        duration_col = find_col(
            daily,
            ["avg_duration_min", "average_duration_min",
             "average_duration_minutes"]
        )

        fare_col = find_col(
            daily,
            ["avg_fare", "average_fare"]
        )

        st.subheader("Daily Trips")
        show_bar(
            daily,
            day_col,
            trips_col,
            "Taxi Trips by Day"
        )

        st.subheader("Average Duration")
        show_line(
            daily,
            day_col,
            duration_col,
            "Average Trip Duration by Day"
        )

        st.subheader("Average Fare")
        show_line(
            daily,
            day_col,
            fare_col,
            "Average Fare by Day"
        )

        show_table(daily, "Daily Demand Data")


# ==========================================
# PICKUP ZONES
# ==========================================

elif section == "Pickup Zones":

    st.header("Pickup Zones Analysis")

    if pickup.empty:
        st.error("Pickup zones data could not be loaded.")

    else:

        zone_col = find_col(
            pickup,
            ["pickup_zone", "zone", "pickup_location",
             "pickup_borough", "borough"]
        )

        trips_col = find_col(
            pickup,
            ["trips", "total_trips", "trip_count",
             "pickup_count", "count"]
        )

        show_bar(
            pickup.head(10),
            zone_col,
            trips_col,
            "Top 10 Pickup Zones"
        )

        show_table(
            pickup.head(10),
            "Top 10 Pickup Zones Data"
        )


# ==========================================
# DROPOFF ZONES
# ==========================================

elif section == "Dropoff Zones":

    st.header("Dropoff Zones Analysis")

    if dropoff.empty:
        st.error("Dropoff zones data could not be loaded.")

    else:

        zone_col = find_col(
            dropoff,
            ["dropoff_zone", "zone", "dropoff_location",
             "dropoff_borough", "borough"]
        )

        trips_col = find_col(
            dropoff,
            ["trips", "total_trips", "trip_count",
             "dropoff_count", "count"]
        )

        show_bar(
            dropoff.head(10),
            zone_col,
            trips_col,
            "Top 10 Dropoff Zones"
        )

        show_table(
            dropoff.head(10),
            "Top 10 Dropoff Zones Data"
        )


# ==========================================
# PERIOD COMPARISON
# ==========================================

elif section == "Period Comparison":

    st.header("Period Comparison Analysis")

    if period.empty:
        st.error("Period comparison data could not be loaded.")

    else:

        period_col = find_col(
            period,
            [
                "time_period",
                "day_type",
                "period",
                "day",
                "category"
            ]
        )

        trips_col = find_col(
            period,
            ["trips", "total_trips", "trip_count"]
        )

        fare_col = find_col(
            period,
            ["avg_fare", "average_fare"]
        )

        show_bar(
            period,
            period_col,
            trips_col,
            "Trips by Period"
        )

        show_bar(
            period,
            period_col,
            fare_col,
            "Average Fare by Period"
        )

        show_table(period, "Period Comparison Data")


# ==========================================
# DATA PREVIEW
# ==========================================

elif section == "Data Preview":

    st.header("Data Preview")

    datasets = {
        "Daily Demand": daily,
        "Hourly Demand": hourly,
        "Pickup Zones": pickup,
        "Dropoff Zones": dropoff,
        "Period Comparison": period
    }

    selected_data = st.selectbox(
        "Choose Dataset",
        list(datasets.keys())
    )

    selected_df = datasets[selected_data]

    if not selected_df.empty:

        st.subheader(selected_data)

        st.write("Rows:", len(selected_df))
        st.write("Columns:", len(selected_df.columns))

        st.dataframe(
            selected_df,
            use_container_width=True
        )

    else:
        st.warning("This dataset is empty or could not be loaded.")
