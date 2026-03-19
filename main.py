import streamlit as st
from actions import add_customer, find_customer_by_name, find_vehicle_by_number
from PIL import Image
import base64

# ── Page Config ──────────────────────────────
st.set_page_config(page_title="VisionPark", layout="wide")

# ── Background Image ──────────────────────────
def set_bg_from_local(image_path):
    try:
        with open(image_path, "rb") as img_file:
            encoded = base64.b64encode(img_file.read()).decode()
        css = f"""
        <style>
        .stApp {{
            background-image: url("data:image/jpg;base64,{encoded}");
            background-size: cover;
            background-repeat: no-repeat;
            background-attachment: fixed;
            background-position: center;
        }}
        </style>
        """
        st.markdown(css, unsafe_allow_html=True)
    except FileNotFoundError:
        pass  # No background image found, skip silently

set_bg_from_local("parking.jpg")

# ── Session State ─────────────────────────────
if "info_value" not in st.session_state:
    st.session_state.info_value = "Waiting for action..."
if "last_msg" not in st.session_state:
    st.session_state.last_msg = None

# ── Title ─────────────────────────────────────
st.markdown("""
<h1 style='text-align: center; color: #4A90E2; font-size: 60px;'>🚗 VisionPark</h1>
""", unsafe_allow_html=True)

# ── Layout ────────────────────────────────────
left_col, right_col = st.columns([2, 1])

with left_col:
    st.markdown(
        "<div style='border:2px solid #4A90E2; padding:20px; border-radius:10px;'>"
        "<h3>📸 Live Feed / Image Preview</h3>"
        "</div>",
        unsafe_allow_html=True
    )
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        "<div style='border:2px solid #4A90E2; padding:20px; border-radius:10px;'>"
        "<h3>ℹ️ Info Console</h3>"
        "</div>",
        unsafe_allow_html=True
    )
    st.text_area("System Info", value=st.session_state.info_value, height=150)

with right_col:
    st.subheader("🛠️ Actions")

    if st.button("➕ Add Customer"):
        st.session_state.action = "add_customer"
    if st.button("🔍 Find Customer by Name"):
        st.session_state.action = "find_customer"
    if st.button("🚘 Find Vehicle By NumberPlate"):
        st.session_state.action = "find_vehicle"
    if st.button("📥 In Camera (Add image)"):
        st.session_state.action = "in_camera"
    if st.button("📤 Out Camera (Add image)"):
        st.session_state.action = "out_camera"
    if st.button("📅 Report Generation by Date"):
        st.session_state.action = "generate_report"

# ── Show last action result message ──────────
if st.session_state.last_msg:
    if st.session_state.last_msg.startswith("✅"):
        st.success(st.session_state.last_msg)
    else:
        st.error(st.session_state.last_msg)
    st.session_state.last_msg = None  # Clear after showing once

# ── Action Execution ──────────────────────────
if "action" in st.session_state and st.session_state.action is not None:
    action = st.session_state.action

    if action == "add_customer":
        custname = st.text_input("Customer Name")
        vehicletype = st.selectbox("Vehicle Type", ["Car", "Bike", "Truck", "Other"])
        regnumber = st.text_input("Vehicle Registration Number")
        if st.button("Submit"):
            msg = add_customer(custname, vehicletype, regnumber)
            st.session_state.info_value = msg
            st.session_state.last_msg = msg
            st.session_state.action = None
            st.rerun()

    elif action == "find_customer":
        name = st.text_input("Enter Customer Name")
        if st.button("Search Customer"):
            result = find_customer_by_name(name)
            if isinstance(result, tuple):
                info_str = "\n".join([
                    f"Customer Name: {result[0]}",
                    f"Vehicle Type:  {result[1]}",
                    f"Park Status:   {result[2]}",
                    f"Reg Number:    {result[3]}"
                ])
                st.success("Customer found.")
                st.session_state.info_value = info_str
            elif isinstance(result, str) and result.startswith("❌"):
                st.error(result)
                st.session_state.info_value = result
            else:
                msg = "❌ Customer not found."
                st.error(msg)
                st.session_state.info_value = msg
            st.rerun()

    elif action == "find_vehicle":
        number = st.text_input("Enter Vehicle Number Plate")
        if st.button("Search Vehicle"):
            result = find_vehicle_by_number(number)
            if isinstance(result, dict):
                info_str = "\n".join([
                    f"Customer Name: {result['custname']}",
                    f"Vehicle Type:  {result['vehicletype']}",
                    f"Park Status:   {result['parkstatus']}",
                    f"Reg Number:    {result['regnumber']}"
                ])
                st.success("Vehicle found.")
                st.session_state.info_value = info_str
            elif isinstance(result, str) and result.startswith("❌"):
                st.error(result)
                st.session_state.info_value = result
            else:
                msg = "❌ Vehicle not found."
                st.error(msg)
                st.session_state.info_value = msg
            st.rerun()

    elif action == "in_camera":
        uploaded_img = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"])
        if uploaded_img is not None:
            image = Image.open(uploaded_img)
            st.image(image, caption="Uploaded Image", width=250)
            if st.button("Process Image", key="in_camera_process_btn"):
                from actions import process_in_camera_image
                messages = process_in_camera_image(image)
                info_str = "\n".join(messages)
                for msg in messages:
                    if msg.startswith("✅"):
                        st.success(msg)
                    elif msg.startswith("❌"):
                        st.error(msg)
                    elif msg.startswith("⚠️"):
                        st.warning(msg)
                st.session_state.info_value = info_str
                st.rerun()

    elif action == "out_camera":
        uploaded_img = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"], key="out_camera_upload")
        if uploaded_img is not None:
            image = Image.open(uploaded_img)
            st.image(image, caption="Uploaded Image", width=250)
            if st.button("Process Image", key="out_camera_process_btn"):
                from actions import process_out_camera_image
                messages = process_out_camera_image(image)
                info_str = "\n".join(messages)
                for msg in messages:
                    if msg.startswith("✅"):
                        st.success(msg)
                    elif msg.startswith("❌"):
                        st.error(msg)
                    elif msg.startswith("⚠️"):
                        st.warning(msg)
                st.session_state.info_value = info_str
                st.rerun()

    elif action == "generate_report":
        selected_date = st.date_input("Select a Date")
        if st.button("Generate Report"):
            from actions import generate_parking_report
            msg = generate_parking_report(selected_date)
            if msg.startswith("✅"):
                st.success(msg)
            else:
                st.error(msg)
            st.session_state.info_value = msg
            st.rerun()