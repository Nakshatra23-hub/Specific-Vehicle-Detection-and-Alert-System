import streamlit as st
from actions import add_customer, find_customer_by_name, find_vehicle_by_number
from PIL import Image


# 1. Page Config
st.set_page_config(page_title="VisionPark", layout="wide")

# Set Background Image

import base64

def set_bg_from_local(image_path):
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

set_bg_from_local("parking.jpg")



# 2. Initialize session state for info_value
if "info_value" not in st.session_state:
    st.session_state.info_value = "Waiting for action..."

# 3. Title
st.markdown("""
    <h1 style='text-align: center; color: #4A90E2; font-size: 60px;'>🚗 VisionPark</h1>
""", unsafe_allow_html=True)

# 4. Layout
left_col, right_col = st.columns([2, 1])

# 5. Left Column: Live Feed & Static Info Console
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
    # **Static** text_area bound to session_state
    info = st.text_area("System Info", value=st.session_state.info_value, height=150)

# 6. Right Column: Actions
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

# 7. Action Execution: update only session_state.info_value
if "action" in st.session_state:
    action = st.session_state.action

    if action == "add_customer":
        custname = st.text_input("Customer Name")
        vehicletype = st.selectbox("Vehicle Type", ["Car", "Bike", "Truck", "Other"])
        regnumber = st.text_input("Vehicle Registration Number")
        if st.button("Submit"):
            msg = add_customer(custname, vehicletype, regnumber)
            st.success(msg)

    elif action == "find_customer":
        name = st.text_input("Enter Customer Name")
        if st.button("Search Customer"):
            result = find_customer_by_name(name)
            if isinstance(result, tuple):
                # Build the info string
                info_str = "\n".join([
                    f"Customer Name: {result[0]}",
                    f"Vehicle Type: {result[1]}",
                    f"Park Status: {result[2]}",
                    f"Reg Number: {result[3]}"
                ])
                st.session_state.info_value = info_str
            else:
                st.session_state.info_value = "❌ Customer not found."

    elif action == "find_vehicle":
        number = st.text_input("Enter Vehicle Number Plate")
        if st.button("Search Vehicle"):
            result = find_vehicle_by_number(number)
            if isinstance(result, dict):
                info_str = "\n".join([
                    f"Customer Name: {result['custname']}",
                    f"Vehicle Type: {result['vehicletype']}",
                    f"Park Status: {result['parkstatus']}",
                    f"Reg Number: {result['regnumber']}"
                ])
                st.session_state.info_value = info_str
                st.success("Vehicle found.")
            else:
                st.session_state.info_value = "❌ Vehicle not found."
    elif action == "in_camera":
        uploaded_img = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"])
        
        if uploaded_img is not None:
            image = Image.open(uploaded_img)
            st.image(image, caption="Uploaded Image", width=250)

            if st.button("Process Image", key="in_camera_process_btn"):
                from actions import process_in_camera_image
                messages = process_in_camera_image(image)

                # Display messages immediately
                info_str = "\n".join(messages)
                for msg in messages:
                    if msg.startswith("✅"):
                        st.success(msg)
                    elif msg.startswith("❌"):
                        st.error(msg)
                    elif msg.startswith("⚠️"):
                        st.warning(msg)

                # Update session_state for the Info Console *after* display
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
