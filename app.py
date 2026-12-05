import streamlit as st
from database import init_db, get_connection
from datetime import datetime
import hashlib
import secrets
import hmac
import sqlite3

init_db()


# Secure password hashing
def hash_password(password):

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        310000
    )

    return salt.hex() + "$" + password_hash.hex()


# Verify password
def verify_password(password, stored_hash):

    try:
        salt_hex, original_hash = stored_hash.split("$")

        salt = bytes.fromhex(salt_hex)

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt,
            310000
        )

        return hmac.compare_digest(
            new_hash.hex(),
            original_hash
        )

    except (ValueError, TypeError):
        return False
# Page configuration
st.set_page_config(
    page_title="Community Blood Donor Network",
    page_icon="🩸",
    layout="wide"
)

# Custom styling
st.markdown("""
<style>
.stApp {
    background-color: #f8f9fc;
}

.main-title {
    text-align: center;
    color: #c62828;
    font-size: 38px;
    font-weight: bold;
}

.subtitle {
    text-align: center;
    color: #555;
    font-size: 18px;
}

.hero {
    background-color: #c62828;
    padding: 35px;
    border-radius: 15px;
    color: white;
    text-align: center;
}

.hero h1 {
    color: white;
    font-size: 34px;
}

.hero p {
    font-size: 18px;
}

</style>
""", unsafe_allow_html=True)


# Sidebar navigation
st.sidebar.title("🩸 Blood Donor Network")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Donor Registration",
        "Search Donors",
        "Emergency Blood Request",
        "Donor Login",
        "Admin Dashboard"
    ]
)


# Homepage
if page == "Home":

    st.markdown(
        '<div class="hero">'
        '<h1>Community Blood Donor Network</h1>'
        '<p>Connecting blood donors with people in need.</p>'
        '<p>Every donor can make a difference!</p>'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.markdown(
        '<h2 class="main-title">Welcome to Our Platform</h2>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">'
        'A community platform for donor registration, '
        'blood group searching and emergency coordination.'
        '</p>',
        unsafe_allow_html=True
    )

    st.write("")
    st.subheader("Our Main Features")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("🩸 **Donor Registration**\n\nRegister as a volunteer blood donor.")

    with col2:
        st.info("🔍 **Search Donors**\n\nFind registered donors by blood group and area.")

    with col3:
        st.info("🚨 **Emergency Requests**\n\nSubmit an emergency blood request.")

    st.write("")
    st.subheader("Why Choose Our Platform?")

    st.write(
        "Our goal is to make community donor coordination "
        "more organized and accessible."
    )

    st.success(
        "Our proposed special feature: Donor Availability "
        "Verification and 30-Day Reconfirmation."
    )

    st.warning(
        "Academic prototype only. For actual blood requirements, "
        "contact a licensed blood bank or hospital."
    )


# Other pages - functionality will be added in upcoming phases
elif page == "Donor Registration":

    st.title("🩸 Donor Registration")
    st.write("Register yourself as a voluntary blood donor.")

    BLOOD_GROUPS = [
        "A+", "A-", "B+", "B-",
        "AB+", "AB-", "O+", "O-"
    ]

    with st.form("donor_registration_form"):

        st.subheader("Personal Information")

        col1, col2 = st.columns(2)

        with col1:
            full_name = st.text_input("Full Name")
            age = st.number_input("Age", min_value=18, max_value=100, value=18)
            gender = st.selectbox(
                "Gender",
                ["Male", "Female", "Other", "Prefer not to say"]
            )
            blood_group = st.selectbox("Blood Group", BLOOD_GROUPS)
            mobile = st.text_input("Mobile Number (10 digits)")

        with col2:
            state = st.text_input("State")
            district = st.text_input("District")
            area = st.text_input("Village / Area")

            last_donation_date = st.text_input(
                "Last Blood Donation Date (YYYY-MM-DD, optional)"
            )

            email = st.text_input("Email Address")

            password = st.text_input(
                "Create Password",
                type="password"
            )

            st.write("Medical Document Verification")

            uploaded_doc = st.file_uploader(
                "Upload Doctor Certificate or Medical Report",
                type=["pdf", "jpg", "jpeg", "png"],
                help="Upload a PDF or image. Maximum size: 5 MB."
            )

        available = st.checkbox(
            "I am currently available to be contacted",
            value=True
        )

        consent = st.checkbox(
            "I agree to be contacted for voluntary blood donor coordination."
        )

        submitted = st.form_submit_button("Register as Donor")

if submitted:

        if not full_name.strip():
            st.error("Please enter your full name.")

        elif not mobile.strip().isdigit() or len(mobile.strip()) != 10:
            st.error("Please enter a valid 10-digit mobile number.")

        elif not state.strip() or not district.strip() or not area.strip():
            st.error("Please enter your complete location.")

        elif "@" not in email.strip():
            st.error("Please enter a valid email address.")

        elif len(password) < 8:
            st.error("Password must contain at least 8 characters.")

        elif uploaded_doc is None:
            st.warning("Please upload your medical document.")

        elif uploaded_doc.size > 5 * 1024 * 1024:
            st.error("Document size must not exceed 5 MB.")

        elif not consent:
            st.warning("Please provide consent before registering.")

        else:
            donation_date = None
            date_valid = True

            if last_donation_date.strip():
                try:
                    datetime.strptime(
                        last_donation_date.strip(),
                        "%Y-%m-%d"
                    )
                    donation_date = last_donation_date.strip()

                except ValueError:
                    st.error("Enter the date in YYYY-MM-DD format.")
                    date_valid = False

            if date_valid:

                confirmation_time = datetime.now().isoformat(
                    timespec="seconds"
                )

                conn = get_connection()

                try:

                    user_cursor = conn.execute("""
                        INSERT INTO users (
                            full_name,
                            email,
                            password_hash,
                            role
                        )
                        VALUES (?, ?, ?, 'donor')
                    """, (
                        full_name.strip(),
                        email.strip().lower(),
                        hash_password(password)
                    ))

                    user_id = user_cursor.lastrowid

                    cursor = conn.execute("""
                        INSERT INTO donors (
                            user_id,
                            full_name,
                            age,
                            gender,
                            blood_group,
                            mobile,
                            state,
                            district,
                            area,
                            last_donation_date,
                            available,
                            consent,
                            last_confirmed_at
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        user_id,
                        full_name.strip(),
                        int(age),
                        gender,
                        blood_group,
                        mobile.strip(),
                        state.strip(),
                        district.strip(),
                        area.strip(),
                        donation_date,
                        int(available),
                        1,
                        confirmation_time
                    ))

                    donor_id = cursor.lastrowid
		                        # Save medical document
                    conn.execute("""
                        INSERT INTO medical_documents (
                            donor_id,
                            filename,
                            file_type,
                            file_data
                        )
                        VALUES (?, ?, ?, ?)
                    """, (
                        donor_id,
                        uploaded_doc.name,
                        uploaded_doc.type or "application/octet-stream",
                        uploaded_doc.getvalue()
                    ))

                    conn.execute("""
                        INSERT INTO availability_history (
                            donor_id,
                            availability
                        )
                        VALUES (?, ?)
                    """, (donor_id, int(available)))

                    conn.commit()

                    st.success(
                        "Registration submitted successfully! "
                        "Your medical document is pending review."
                    )
                    st.info(f"Your Donor ID is: {donor_id}")

                except sqlite3.IntegrityError:
                    conn.rollback()
                    st.error("This email is already registered.")

                except Exception as e:
                    conn.rollback()
                    st.error(f"Registration failed: {e}")

                finally:
                    conn.close()
elif page == "Search Donors":

    st.title("🔍 Search Blood Donors")

    st.write(
        "Find registered volunteer donors using blood group and location."
    )

    st.info(
        "Phone numbers and names are not displayed publicly. "
        "Contact the administrator for donor coordination."
    )

    st.divider()

    with st.form("donor_search_form"):

        col1, col2 = st.columns(2)

        with col1:
            wanted = st.selectbox(
                "Select Blood Group",
                ["All", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
            )

            district = st.text_input("Enter District")

        with col2:
            area = st.text_input("Enter Village / Area")

        search_button = st.form_submit_button(
            "Search Donors",
            use_container_width=True
        )

    if search_button:

        query = """
            SELECT id, blood_group, district, area, last_confirmed_at
            FROM donors
            WHERE consent = 1
	    AND available = 1
	    AND needs_reconfirmation = 0
        """

        params = []

        if wanted != "All":
            query += " AND blood_group = ?"
            params.append(wanted)

        if district.strip():
            query += " AND LOWER(district) LIKE ?"
            params.append("%" + district.strip().lower() + "%")

        if area.strip():
            query += " AND LOWER(area) LIKE ?"
            params.append("%" + area.strip().lower() + "%")

        query += " ORDER BY id DESC"

        conn = get_connection()

        try:
            rows = conn.execute(query, params).fetchall()
        finally:
            conn.close()

        st.divider()

        if rows:

            st.success(f"Found {len(rows)} matching donor(s).")

            for donor in rows:

                with st.container():

                    st.subheader(
                        f"🩸 Donor ID: {donor['id']}"
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        st.write(
                            f"**Blood Group:** {donor['blood_group']}"
                        )

                        st.write(
                            f"**District:** {donor['district']}"
                        )

                    with col2:
                        st.write(
                            f"**Area:** {donor['area']}"
                        )

                        st.write(
                            f"**Last Confirmed:** "
                            f"{donor['last_confirmed_at'] or 'Not recorded'}"
                        )

                    st.divider()

        else:

            st.warning(
                "No matching volunteer records found. "
                "Contact a licensed blood bank or hospital."
            )

elif page == "Emergency Blood Request":

    st.title("🚨 Emergency Blood Request")

    st.write(
        "Submit the details of the blood requirement."
    )

    st.warning(
        "For urgent medical needs, contact a licensed blood bank "
        "or hospital directly. Submitting this form does not guarantee blood availability."
    )

    BLOOD_GROUPS = [
        "A+", "A-", "B+", "B-",
        "AB+", "AB-", "O+", "O-"
    ]

    with st.form("emergency_request_form"):

        st.subheader("Patient Information")

        patient_name = st.text_input("Patient Name")

        col1, col2 = st.columns(2)

        with col1:
            blood_group = st.selectbox(
                "Required Blood Group",
                BLOOD_GROUPS
            )

            units = st.number_input(
                "Required Units",
                min_value=1,
                max_value=20,
                value=1
            )

            emergency_level = st.selectbox(
                "Emergency Level",
                ["Normal", "Urgent", "Critical"]
            )

        with col2:
            required_date = st.date_input(
                "Required Date",
                min_value=datetime.today().date()
            )

            contact_number = st.text_input(
                "Contact Number (10 digits)"
            )

        st.subheader("Hospital Information")

        hospital_name = st.text_input("Hospital Name")

        hospital_location = st.text_input(
            "Hospital Location / District"
        )

        submitted = st.form_submit_button(
            "Submit Emergency Request",
            use_container_width=True
        )

    if submitted:

        if not patient_name.strip():
            st.error("Please enter the patient name.")

        elif not contact_number.strip().isdigit() or len(contact_number.strip()) != 10:
            st.error("Please enter a valid 10-digit contact number.")

        elif not hospital_name.strip():
            st.error("Please enter the hospital name.")

        elif not hospital_location.strip():
            st.error("Please enter the hospital location.")

        else:

            conn = get_connection()

            try:

                cursor = conn.execute("""
                    INSERT INTO emergency_requests (
                        patient_name,
                        blood_group,
                        units,
                        hospital_name,
                        hospital_location,
                        contact_number,
                        emergency_level,
                        required_date
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    patient_name.strip(),
                    blood_group,
                    int(units),
                    hospital_name.strip(),
                    hospital_location.strip(),
                    contact_number.strip(),
                    emergency_level,
                    required_date.isoformat()
                ))

                request_id = cursor.lastrowid

                conn.commit()

                st.success(
                    "Emergency request submitted successfully!"
                )

                st.info(
                    f"Your Request ID is: {request_id}"
                )

                st.write(
                    "Please contact the hospital or licensed blood bank "
                    "directly for immediate assistance."
                )

            except Exception:
                conn.rollback()
                st.error("Unable to submit request. Please try again.")

            finally:
                conn.close()

elif page == "Donor Login":

    st.title("👤 Donor Login")

    # Initialize donor login session
    if "donor_user_id" not in st.session_state:
        st.session_state.donor_user_id = None

    # Login form
    if st.session_state.donor_user_id is None:

        st.subheader("Login to Your Account")

        with st.form("donor_login_form"):

            email = st.text_input("Email Address")

            password = st.text_input(
                "Password",
                type="password"
            )

            login = st.form_submit_button("Login")

        if login:

            conn = get_connection()

            user = conn.execute("""
                SELECT id, password_hash
                FROM users
                WHERE email = ? AND role = 'donor'
            """, (email.strip().lower(),)).fetchone()

            conn.close()

            if user and verify_password(
                password,
                user["password_hash"]
            ):

                st.session_state.donor_user_id = user["id"]

                st.success("Login successful!")
                st.rerun()

            else:

                st.error("Invalid email address or password.")

    # Personal donor dashboard
    else:

        conn = get_connection()

        donor = conn.execute("""
            SELECT *
            FROM donors
            WHERE user_id = ?
        """, (st.session_state.donor_user_id,)).fetchone()

        conn.close()

        if donor:

            st.success(
                f"Welcome, {donor['full_name']}!"
            )

            st.subheader("Your Donor Profile")

            col1, col2 = st.columns(2)

            with col1:
                st.write(f"**Name:** {donor['full_name']}")
                st.write(f"**Blood Group:** {donor['blood_group']}")
                st.write(f"**Age:** {donor['age']}")

            with col2:
                st.write(f"**District:** {donor['district']}")
                st.write(f"**Area:** {donor['area']}")

            st.divider()
		            

            # Medical Document Verification
            st.subheader("Medical Document Verification")

            st.write(
                "Upload a relevant medical screening report "
                "or doctor-issued certificate for review."
            )

            st.info(
                "Accepted formats: PDF, JPG, JPEG and PNG. "
                "Maximum file size: 5 MB."
            )

            uploaded_doc = st.file_uploader(
                "Choose Medical Document",
                type=["pdf", "jpg", "jpeg", "png"],
                key=f"medical_upload_{donor['id']}"
            )

            if st.button(
                "Submit Document for Review",
                key=f"submit_medical_{donor['id']}"
            ):

                if uploaded_doc is None:
                    st.error("Please select a document first.")

                elif uploaded_doc.size > 5 * 1024 * 1024:
                    st.error("File size must not exceed 5 MB.")

                else:
                    conn = get_connection()

                    try:
                        conn.execute("""
                            INSERT INTO medical_documents (
                                donor_id,
                                filename,
                                file_type,
                                file_data
                            )
                            VALUES (?, ?, ?, ?)
                        """, (
                            donor["id"],
                            uploaded_doc.name,
                            uploaded_doc.type,
                            uploaded_doc.getvalue()
                        ))

                        conn.commit()

                        st.success(
                            "Medical document submitted successfully!"
                        )

                        st.rerun()

                    except Exception as e:
                        conn.rollback()
                        st.error(f"Upload failed: {e}")

                    finally:
                        conn.close()

            st.subheader("Your Submitted Documents")

            conn = get_connection()

            documents = conn.execute("""
                SELECT *
                FROM medical_documents
                WHERE donor_id = ?
                ORDER BY id DESC
            """, (donor["id"],)).fetchall()

            conn.close()

            if documents:

                for doc in documents:

                    with st.expander(
                        f"{doc['filename']} - {doc['review_status']}"
                    ):

                        st.write(
                            f"Upload Date: {doc['uploaded_at']}"
                        )

                        st.write(
                            f"Status: {doc['review_status']}"
                        )

                        if doc["review_notes"]:
                            st.write(
                                f"Review Notes: {doc['review_notes']}"
                            )

                        st.download_button(
                            "Download My Document",
                            data=doc["file_data"],
                            file_name=doc["filename"],
                            mime=doc["file_type"],
                            key=f"download_medical_{doc['id']}"
                        )

            else:
                st.info("No medical documents submitted yet.")

            st.divider()

            st.subheader("Manage Your Availability")

            st.subheader("Manage Your Availability")

            if donor["available"]:
                st.success("Your current status: Available")
            else:
                st.warning("Your current status: Unavailable")

            st.write(
                f"Last confirmed: "
                f"{donor['last_confirmed_at'] or 'Not recorded'}"
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button("Confirm Availability"):

                    confirmation_time = datetime.now().isoformat(
                        timespec="seconds"
                    )

                    conn = get_connection()

                    conn.execute("""
    			UPDATE donors
   			SET available = 1,
        		needs_reconfirmation = 0,
       			last_confirmed_at = ?
    			WHERE user_id = ?
			""", (
    			confirmation_time,
    			st.session_state.donor_user_id
		     ))
                    conn.execute("""
                        INSERT INTO availability_history (
                            donor_id,
                            availability
                        )
                        VALUES (?, 1)
                    """, (donor["id"],))

                    conn.commit()
                    conn.close()

                    st.success("Availability confirmed!")
                    st.rerun()

            with col2:

                if st.button("Mark Unavailable"):

                    conn = get_connection()

                    conn.execute("""
                        UPDATE donors
                        SET available = 0
                        WHERE user_id = ?
                    """, (st.session_state.donor_user_id,))

                    conn.execute("""
                        INSERT INTO availability_history (
                            donor_id,
                            availability
                        )
                        VALUES (?, 0)
                    """, (donor["id"],))

                    conn.commit()
                    conn.close()

                    st.warning("You are now marked unavailable.")
                    st.rerun()

        else:

            st.error("Donor profile not found.")

        st.divider()

        if st.button("Logout"):

            st.session_state.donor_user_id = None
            st.rerun()
elif page == "Admin Dashboard":

    st.title("🔐 Administrator Dashboard")

    # Initialize admin login state
    if "admin_authenticated" not in st.session_state:
        st.session_state.admin_authenticated = False

    # Admin login
    if not st.session_state.admin_authenticated:

        st.subheader("Administrator Login")

        with st.form("admin_login_form"):

            password = st.text_input(
                "Enter Admin Password",
                type="password"
            )

            login = st.form_submit_button("Login")

        if login:

            try:
                correct_password = st.secrets["admin_password"]

                if password == correct_password:
                    st.session_state.admin_authenticated = True
                    st.rerun()

                else:
                    st.error("Incorrect password!")

            except Exception:
                st.error(
                    "Admin password is not configured. "
                    "Check .streamlit/secrets.toml"
                )

    # Admin dashboard after login
    else:

        if st.button("Logout"):
            st.session_state.admin_authenticated = False
            st.rerun()

        # Get database information
        conn = get_connection()

        total_donors = conn.execute(
            "SELECT COUNT(*) FROM donors"
        ).fetchone()[0]

        available_donors = conn.execute(
            "SELECT COUNT(*) FROM donors WHERE available=1 AND consent=1"
        ).fetchone()[0]

        total_requests = conn.execute(
            "SELECT COUNT(*) FROM emergency_requests"
        ).fetchone()[0]

        pending_requests = conn.execute(
            "SELECT COUNT(*) FROM emergency_requests WHERE status='Pending'"
        ).fetchone()[0]

        donors = conn.execute(
            "SELECT * FROM donors ORDER BY id DESC"
        ).fetchall()

        requests = conn.execute(
            "SELECT * FROM emergency_requests ORDER BY id DESC"
        ).fetchall()

        conn.close()

        # Dashboard statistics
        st.subheader("Dashboard Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Donors", total_donors)
        col2.metric("Available Donors", available_donors)
        col3.metric("Total Requests", total_requests)
        col4.metric("Pending Requests", pending_requests)

        st.divider()

        # Donor records
        st.subheader("🩸 Registered Donors")

        if donors:

            for donor in donors:

                with st.expander(
                    f"Donor #{donor['id']} - {donor['full_name']}"
                ):

                    st.write(f"**Age:** {donor['age']}")
                    st.write(f"**Blood Group:** {donor['blood_group']}")
                    st.write(f"**Mobile:** {donor['mobile']}")
                    st.write(f"**District:** {donor['district']}")
                    st.write(f"**Area:** {donor['area']}")

                    if donor["needs_reconfirmation"]:
                        st.warning("⚠️ Status: Needs Reconfirmation")

                    elif donor["available"]:
                        st.success("✅ Status: Available")

                    else:
                        st.info("Status: Unavailable")

                    st.write(
                        f"**Last Confirmed:** "
                        f"{donor['last_confirmed_at'] or 'Never'}"
                    )

                    st.write(
                        f"**Consent:** "
                        f"{'Yes' if donor['consent'] else 'No'}"
                    )

        else:
            st.info("No donors registered yet.")

        st.divider()

        # Update donor availability
        st.subheader("Update Donor Availability")

        if donors:

            donor_options = {
                f"#{d['id']} - {d['full_name']} ({d['blood_group']})": d
                for d in donors
            }

            selected_donor_name = st.selectbox(
                "Select Donor",
                list(donor_options.keys())
            )

            selected_donor = donor_options[selected_donor_name]

            new_availability = st.selectbox(
                "Set Availability",
                ["Available", "Unavailable"],
                index=0 if selected_donor["available"] else 1
            )

            if st.button("Update Donor"):

                status_value = 1 if new_availability == "Available" else 0

                conn = get_connection()

                conn.execute(
                    "UPDATE donors SET available=? WHERE id=?",
                    (status_value, selected_donor["id"])
                )

                conn.execute(
                    """
                    INSERT INTO availability_history
                    (donor_id, availability)
                    VALUES (?, ?)
                    """,
                    (selected_donor["id"], status_value)
                )

                conn.commit()
                conn.close()

                st.success("Donor availability updated!")
                st.rerun()

        st.divider()

        # Emergency requests
        st.subheader("🚨 Emergency Blood Requests")

        if requests:

            for request in requests:

                with st.expander(
                    f"Request #{request['id']} - {request['blood_group']} - {request['status']}"
                ):

                    st.write(f"**Patient:** {request['patient_name']}")
                    st.write(f"**Blood Group:** {request['blood_group']}")
                    st.write(f"**Units:** {request['units']}")
                    st.write(f"**Hospital:** {request['hospital_name']}")
                    st.write(f"**Location:** {request['hospital_location']}")
                    st.write(f"**Contact:** {request['contact_number']}")
                    st.write(f"**Emergency Level:** {request['emergency_level']}")

                    status_options = [
                        "Pending",
                        "Contacted",
                        "In Progress",
                        "Completed",
                        "Cancelled"
                    ]

                    current_status = request["status"]

                    status_index = (
                        status_options.index(current_status)
                        if current_status in status_options
                        else 0
                    )

                    new_status = st.selectbox(
                        "Update Request Status",
                        status_options,
                        index=status_index,
                        key=f"status_{request['id']}"
                    )

                    if st.button(
                        "Save Request Status",
                        key=f"save_{request['id']}"
                    ):

                        conn = get_connection()

                        conn.execute(
                            """
                            UPDATE emergency_requests
                            SET status=?
                            WHERE id=?
                            """,
                            (new_status, request["id"])
                        )

                        conn.commit()
                        conn.close()

                        st.success("Request status updated!")
                        st.rerun()

        else:
            st.info("No emergency requests available.")