# 🩸 Community Blood Donor Network

## 📌 Introduction

The Community Blood Donor Network is a Python-based web application developed using Streamlit. The main objective of this project is to create a platform that connects voluntary blood donors with people in need of blood. It provides features such as donor registration, blood group searching, emergency blood requests, and donor availability management.

The system helps organize donor information and supports community-based blood donation coordination.

## 🎯 Objectives

- To provide a platform for voluntary blood donor registration.
- To help users search for donors based on blood group and location.
- To facilitate the submission of emergency blood requests.
- To maintain donor availability information.
- To provide an administrator dashboard for managing donor records and requests.

## ✨ Features

### 🩸 Donor Registration
- Register as a voluntary blood donor.
- Enter personal information and blood group.
- Upload medical documents for review.
- Provide consent for donor coordination.

### 🔍 Search Donors
- Search donors by blood group.
- Filter donors by district and area.
- Display donor availability and confirmation information.
- Protect donor contact information from public display.

### 🚨 Emergency Blood Request
- Submit emergency blood requirements.
- Enter patient and hospital details.
- Specify required blood group, units, and emergency level.
- Generate a request ID.

### 👤 Donor Login
- Secure donor login using email and password.
- View personal donor profile.
- Submit medical documents.
- Manage donor availability.
- Confirm availability.

### 🔐 Admin Dashboard
- Administrator login.
- View total registered donors.
- Monitor available donors.
- View emergency blood requests.
- Update donor availability.
- Manage emergency request status.

### 📅 Donor Availability Verification
- Donors can reconfirm their availability.
- Availability status is maintained in the database.
- Availability history is recorded.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application programming |
| Streamlit | Web application interface |
| SQLite | Database management |
| SQL | Database operations |
| HTML & CSS | Custom interface styling |
| Git & GitHub | Version control and project hosting |

## 📂 Project Structure

```text
Community-Blood-Donor-Network/
│
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── screenshots/
    ├── home.png
    ├── registration.png
    ├── search.png
    └── dashboard.png
```

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/Community-Blood-Donor-Network.git
```

### Step 2: Navigate to the Project Folder

```bash
cd Community-Blood-Donor-Network
```

### Step 3: Install Required Libraries

```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
streamlit run app.py
```

The application will open in your default web browser.

## 💻 Requirements

- Python 3.10 or later
- Streamlit
- SQLite
- Web browser
- VS Code (recommended)

## 🔮 Future Scope

The project can be enhanced by integrating email and SMS notifications for emergency blood requests, implementing advanced donor verification, adding location-based donor search, and deploying the application on a cloud platform. A mobile application and real-time donor notification system can also be developed to improve accessibility and usability.

## ⚠️ Disclaimer

This project is developed as an academic mini-project for learning and demonstration purposes. It is not a substitute for professional medical services. For actual blood requirements, users should contact licensed blood banks or hospitals directly.

## 👨‍💻 Project Information

**Project Name:** Community Blood Donor Network  
**Project Type:** Academic Mini Project  
**Domain:** Web Application Development  
**Language:** Python  
**Framework:** Streamlit  
**Database:** SQLite

---

⭐ If you find this project useful, consider giving the repository a star!
