# Trainer Management System

A web-based Trainer Management System built using Streamlit, FastAPI, and Supabase. This application allows trainers to create and manage their profiles, manage students, upload notes, and assign tasks through a simple interface.

## 🚀 Features

### 1. Trainer Profile

- Create trainer profile.
- Update trainer details.
- Upload and update profile picture.
- Delete trainer profile.

### 2. Student Management

- Add students.
- Update student details.
- Delete student records.
- Upload and manage student resumes.

### 3. Notes Management

- Upload notes in PDF, DOC, and DOCX formats.
- Edit notes.
- Delete notes.
- Preview uploaded PDF files.

### 4. Tasks Management

- Upload task documents.
- Edit task details and replace documents.
- Delete tasks.
- Preview uploaded PDF files.

## 🛠️ Technologies Used

- Python
- Streamlit
- FastAPI
- Supabase
- Requests

## 📁 Project Structure

```text
MallaReddy15DaysBootcamp/
│
├── be.py
├── fe.py
│
└── pages/
    ├── invalid.py
    ├── notes_page.py
    ├── tasks_page.py
    ├── trainer_dashboard.py
    ├── trainer_profile.py
    ├── trainer_student_features.py
    └── student_dashboard.py
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/VSreeHarshitha/15_days_training.git
```

### 2. Navigate to the Project Folder

```bash
cd 15_days_training/MallaReddy15DaysBootcamp
```

### 3. Install Dependencies

```bash
pip install streamlit fastapi uvicorn supabase requests
```

### 4. Configure Supabase

Add your Supabase project URL and publishable key in the application configuration.

Create the required database tables and Storage buckets in Supabase.

### 5. Run the Backend

```bash
python -m uvicorn be:fastapi_obj --reload
```

### 6. Run the Frontend

Open another terminal and execute:

```bash
python -m streamlit run fe.py
```

## 🗄️ Database

The application uses Supabase PostgreSQL for storing:

- User information
- Trainer profiles
- Student details
- Notes metadata
- Task metadata

Supabase Storage is used for storing profile pictures, resumes, notes, and task documents.

## 🔐 Security

- Supabase credentials should be stored securely.
- Do not commit secret keys or service role keys to GitHub.
- Configure appropriate Row Level Security (RLS) policies before production deployment.

## 👩‍💻 Author

**Sree Harshitha**

GitHub: [VSreeHarshitha](https://github.com/VSreeHarshitha)

---

Built as part of the 15 Days Training Program.
