import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px

st.set_page_config(
    page_title="AssetManager AI",
    page_icon="💻",
    layout="wide"
)

# ==========================================
# SAMPLE DATA
# ==========================================

today = datetime.now()

hardware_df = pd.DataFrame({
    "Asset ID": ["HW001","HW002","HW003","HW004","HW005"],
    "Device Type": ["Laptop","Server","Desktop","Firewall","Laptop"],
    "Make/Model": ["Dell Latitude","HP DL380","Lenovo M720","Fortinet 100F","MacBook Pro"],
    "Owner": ["Finance","IT","HR","Network Team","Marketing"],
    "Location": ["HQ","Data Center","HQ","HQ","Remote"],
    "Status": ["In Use","In Use","Repair","In Use","In Use"],
    "Book Value": [1200,8000,650,4000,2200],
    "Vendor EOL": [
        today + timedelta(days=500),
        today + timedelta(days=200),
        today + timedelta(days=90),
        today - timedelta(days=10),
        today + timedelta(days=700)
    ]
})

licenses_df = pd.DataFrame({
    "Software": [
        "Microsoft Office",
        "Adobe Creative Cloud",
        "Salesforce",
        "Zoom Enterprise",
        "Power BI Pro"
    ],
    "Purchased": [500,120,300,200,100],
    "In Use": [420,60,280,190,45],
    "Unused Days": [20,120,10,15,180],
    "Expiry Date": [
        today + timedelta(days=170),
        today + timedelta(days=80),
        today + timedelta(days=40),
        today + timedelta(days=15),
        today + timedelta(days=250)
    ]
})

compliance_df = pd.DataFrame({
    "Software": [
        "Microsoft Office",
        "Adobe Creative Cloud",
        "Salesforce",
        "Power BI Pro"
    ],
    "Installed": [520,130,280,120],
    "Licensed": [500,120,300,100],
    "List Price": [250,600,1200,150]
})

# ==========================================
# CALCULATIONS
# ==========================================

licenses_df["Utilization %"] = (
    licenses_df["In Use"] /
    licenses_df["Purchased"] * 100
).round(2)

licenses_df["Waste Licenses"] = (
    licenses_df["Purchased"] -
    licenses_df["In Use"]
)

licenses_df["Renewal In Days"] = (
    licenses_df["Expiry Date"] -
    today
).dt.days

compliance_df["Excess"] = (
    compliance_df["Installed"] -
    compliance_df["Licensed"]
)

compliance_df["Excess"] = compliance_df["Excess"].apply(
    lambda x: max(x, 0)
)

compliance_df["Exposure $"] = (
    compliance_df["Excess"] *
    compliance_df["List Price"]
)

total_exposure = compliance_df["Exposure $"].sum()

unused_licenses = licenses_df[
    licenses_df["Unused Days"] > 90
]

# ==========================================
# HEADER
# ==========================================

st.title("💻 AssetManager AI")
st.subheader(
    "Autonomous IT Asset & Software License Management Agent"
)

# ==========================================
# KPI SECTION
# ==========================================

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Assets",
        len(hardware_df)
    )

with col2:
    st.metric(
        "Software Titles",
        len(licenses_df)
    )

with col3:
    st.metric(
        "Compliance Exposure",
        f"${total_exposure:,.0f}"
    )

with col4:
    st.metric(
        "Unused Licenses",
        int(unused_licenses["Waste Licenses"].sum())
    )

# ==========================================
# ASSET INVENTORY
# ==========================================

st.header("📦 Asset Inventory")

st.dataframe(
    hardware_df,
    use_container_width=True
)

# ==========================================
# LICENSE UTILIZATION
# ==========================================

st.header("📊 License Utilization")

fig = px.bar(
    licenses_df,
    x="Software",
    y="Utilization %",
    text="Utilization %",
    title="Software License Utilization"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.dataframe(
    licenses_df,
    use_container_width=True
)

# ==========================================
# WASTE DETECTION
# ==========================================

st.header("💰 License Waste Detection")

waste = licenses_df[
    licenses_df["Unused Days"] > 90
]

if len(waste) > 0:
    st.warning(
        "Unused licenses detected. Recommend reclaiming."
    )
    st.dataframe(
        waste,
        use_container_width=True
    )
else:
    st.success("No license waste detected.")

# ==========================================
# COMPLIANCE AUDIT
# ==========================================

st.header("🛡 Compliance Audit")

st.dataframe(
    compliance_df,
    use_container_width=True
)

violations = compliance_df[
    compliance_df["Excess"] > 0
]

if len(violations) > 0:
    st.error(
        f"Compliance Risk Detected. Exposure: ${total_exposure:,.0f}"
    )
else:
    st.success("All software titles compliant.")

# ==========================================
# RENEWAL CALENDAR
# ==========================================

st.header("📅 Renewal Management")

renewals = licenses_df.sort_values(
    by="Renewal In Days"
)

for _, row in renewals.iterrows():

    days = row["Renewal In Days"]

    if days <= 7:
        st.error(
            f"{row['Software']} expires in {days} days"
        )

    elif days <= 30:
        st.warning(
            f"{row['Software']} expires in {days} days"
        )

    elif days <= 90:
        st.info(
            f"{row['Software']} expires in {days} days"
        )

st.dataframe(
    renewals[
        [
            "Software",
            "Expiry Date",
            "Renewal In Days"
        ]
    ],
    use_container_width=True
)

# ==========================================
# HARDWARE LIFECYCLE
# ==========================================

st.header("🖥 Hardware Lifecycle Management")

hardware_df["Days To EOL"] = (
    hardware_df["Vendor EOL"] -
    today
).dt.days

for _, row in hardware_df.iterrows():

    if row["Days To EOL"] < 0:
        st.error(
            f"{row['Asset ID']} is past vendor EOL"
        )

    elif row["Days To EOL"] < 180:
        st.warning(
            f"{row['Asset ID']} approaching EOL"
        )

st.dataframe(
    hardware_df,
    use_container_width=True
)

# ==========================================
# COST OPTIMIZATION
# ==========================================

st.header("🚀 Cost Optimization Opportunities")

opportunities = []

for _, row in waste.iterrows():

    opportunities.append({
        "Opportunity":
        f"Reclaim {row['Software']} licenses",
        "Potential Savings":
        row["Waste Licenses"] * 100
    })

opt_df = pd.DataFrame(opportunities)

if not opt_df.empty:

    st.dataframe(
        opt_df,
        use_container_width=True
    )

    st.success(
        f"Estimated Savings: "
        f"${opt_df['Potential Savings'].sum():,.0f}"
    )

else:
    st.success(
        "No optimization opportunities detected."
    )

# ==========================================
# CHARGEBACKS
# ==========================================

st.header("🏢 Department Chargebacks")

chargeback = pd.DataFrame({
    "Department":
    ["Finance","IT","HR","Marketing","Network Team"],
    "Monthly IT Cost":
    [3500,12000,1800,2500,7000]
})

fig2 = px.pie(
    chargeback,
    names="Department",
    values="Monthly IT Cost",
    title="IT Cost Allocation"
)

st.plotly_chart(
    fig2,
    use_container_width=True
)

st.dataframe(
    chargeback,
    use_container_width=True
)

st.success(
    "AssetManager AI monitoring assets, licenses, renewals, compliance and optimization opportunities."
)