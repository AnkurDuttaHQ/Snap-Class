# SnapClass – Make Attendance Faster with AI
<p align="center">
  <strong>Smart Attendance. Powered by AI.</strong>
</p>

<p align="center">
  An AI-powered attendance management platform that simplifies classroom attendance using face recognition and voice recognition.
</p>

<p align="center">
  <a href="https://snapclass-mainq.streamlit.app/">🚀 Live Demo</a>
</p>

---

## 📌 About the Project

**SnapClass** is an AI-powered attendance management system designed to make traditional classroom attendance smarter, faster, and more efficient.

The platform uses artificial intelligence to recognize students through classroom photographs and voice recordings, helping teachers automate attendance while maintaining digital attendance records.

SnapClass provides separate dashboards for teachers and students, subject management, enrollment functionality, and attendance tracking through a centralized database.

## ✨ Key Features

### 🤖 AI-Based Attendance
- **Face Recognition:** Detect and recognize registered students from classroom photographs.
- **Voice Recognition:** Identify enrolled students through classroom audio recordings.
- **Automated Attendance:** Automatically classify enrolled students as present or absent.
- **Attendance Review:** Teachers can review attendance results before confirming and saving them.

### 👨‍🏫 Teacher Dashboard
- Create and manage subjects.
- Share subject enrollment invitations.
- Add classroom photographs for face-based attendance.
- Take attendance using voice recognition.
- View attendance records.
- Monitor student attendance percentages.
- Identify students below the 75% attendance threshold.
- Export attendance reports in CSV and Excel formats.

### 👨‍🎓 Student Dashboard
- Access enrolled subjects.
- View subject information.
- Monitor personal attendance records.
- Track attendance percentages.

### 📚 Subject Management
- Subject creation and management.
- Student enrollment.
- QR-code-based subject invitations.
- Email-based subject invitations.

### 📊 Attendance Management
- Session-wise attendance records.
- Student-wise attendance summaries.
- Present and absent tracking.
- Attendance percentage calculation.
- 75% attendance threshold monitoring.
- CSV and Excel report exports.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend & UI | Streamlit |
| Backend | Python |
| Database | Supabase |
| Face Recognition | face_recognition, dlib |
| Machine Learning | Scikit-learn |
| Voice Recognition | Resemblyzer |
| Data Processing | NumPy, Pandas |
| Image Processing | Pillow |
| Visualization | Matplotlib, Seaborn |
| QR Code Generation | Segno |
| Deployment | Streamlit Community Cloud |

## 🏗️ Project Architecture

```text
SnapClass/
│
├── app.py
│
├── src/
│   ├── screens/
│   │   ├── student_screen.py
│   │   └── teacher_screen.py
│   │
│   ├── pipelines/
│   │   ├── face_recognisition_model.py
│   │   └── voice_recognition.py
│   │
│   ├── database/
│   │   ├── db.py
│   │   └── config.py
│   │
│   ├── components/
│   │   ├── subject_card.py
│   │   ├── share_subject_dialog.py
│   │   ├── voice_attendance_dialog.py
│   │   └── attendance_dialog_results.py
│   │
│   └── ui/
│       └── camera_style.py
│
├── .streamlit/
│   └── secrets.toml
│
├── requirements.txt
└── README.md
```

*The structure above highlights the main project modules; additional files may exist in the repository.*

## ⚙️ Installation and Setup

Follow these steps to run SnapClass locally.

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
```

```bash
cd YOUR_REPOSITORY
```

Replace the repository URL with your actual GitHub repository URL.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Supabase

Create a Supabase project and configure your connection credentials.

Create the following file:

```text
.streamlit/secrets.toml
```

Add your credentials using the variable names expected by `src/database/config.py`.

Example:

```toml
SUPABASE_URL = "YOUR_SUPABASE_PROJECT_URL"
SUPABASE_KEY = "YOUR_SUPABASE_KEY"
```

**Important:** Never commit your actual Supabase secret key or other private credentials to GitHub.

### 5. Run the application

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

## 📦 Dependencies

The project uses Python libraries including:

- streamlit
- numpy
- pandas
- matplotlib
- seaborn
- scikit-learn
- dlib-bin
- face_recognition_models
- setuptools
- supabase
- bcrypt
- segno
- pillow
- openpyxl

Additional dependencies may be required for the voice recognition pipeline, depending on its current implementation.

## ☁️ Deployment

SnapClass is deployed using **Streamlit Community Cloud**.

🌐 **Live Application:**  
https://snapclass-mainq.streamlit.app/

Deployment configuration:
- Hosting: Streamlit Community Cloud
- Python version: 3.13
- Database: Supabase
- Dependency management: `requirements.txt`
- Secrets management: Streamlit Secrets

## 🗄️ Supabase Free-Tier Maintenance and Recovery

### Supabase project inactivity

SnapClass uses Supabase as its database. On the Supabase Free plan, projects with low activity may be paused after a period of inactivity (commonly seven days). A paused project can be resumed from the Supabase dashboard.

In one recovery incident, the original project remained stuck in the **Coming up** state after resume, and some services did not become available. Since the dashboard could not access the database tools, the project could not be repaired from the SQL Editor. A replacement Supabase project was created and the SnapClass database schema was recreated there.

The application uses these tables:

- `teachers`
- `students`
- `subjects`
- `subject_students`
- `attendence_logs`

> Recreating the schema restores the database structure, not the original records, database policies, triggers, or other project configuration. Keep a separate backup/export of important data and database configuration.

### Optional GitHub Actions keep-alive workflow

A scheduled GitHub Actions workflow can make a lightweight, read-only request to the database to generate regular activity. This is a best-effort measure and **does not guarantee** that Supabase will never pause a Free project. GitHub scheduled workflows can also be delayed or skipped.

Create the following repository secrets under **GitHub → Settings → Secrets and variables → Actions**:

- `SUPABASE_URL`: the Supabase project URL.
- `SUPABASE_SECRET_KEY`: the Supabase secret key. Keep this private.

Create `.github/workflows/supabase-keepalive.yml`:

```yaml
name: Supabase Keep Alive

on:
  schedule:
    - cron: "17 3 * * *"
  workflow_dispatch:

permissions:
  contents: read

jobs:
  keep-supabase-active:
    runs-on: ubuntu-latest
    steps:
      - name: Check Supabase database activity
        env:
          SUPABASE_URL: ${{ secrets.SUPABASE_URL }}
          SUPABASE_SECRET_KEY: ${{ secrets.SUPABASE_SECRET_KEY }}
        run: |
          set -e
          if [ -z "$SUPABASE_URL" ] || [ -z "$SUPABASE_SECRET_KEY" ]; then
            echo "Missing Supabase GitHub secrets."
            exit 1
          fi
          curl --fail --silent --show-error \
            --output /dev/null \
            --write-out "Supabase HTTP status: %{http_code}\\n" \
            "$SUPABASE_URL/rest/v1/teachers?select=teacher_id&limit=1" \
            -H "apikey: $SUPABASE_SECRET_KEY"
```

The schedule above runs daily at 03:17 UTC (08:47 IST). It reads at most one teacher ID and does not modify database records. You can also run it manually from the repository's **Actions** tab using **Run workflow**.

For local Streamlit configuration, the application continues to read `SUPABASE_URL` and `SUPABASE_KEY` from `.streamlit/secrets.toml`. The GitHub Actions secret name `SUPABASE_SECRET_KEY` is separate; the workflow maps it to its own environment variable. Do not commit either secret to the repository or expose a secret key in browser-side code.

## 🔐 Security Considerations

- Database credentials should be stored securely.
- Never expose Supabase secret keys in source code.
- Access to teacher and student features should follow the application's authentication and authorization logic.
- Attendance records should only be accessible to authorized users.
- Camera and microphone access require appropriate browser permissions.

## 🚀 Future Improvements

Potential improvements for future versions include:

- Real-time classroom attendance monitoring.
- Improved face recognition accuracy and anti-spoofing.
- Enhanced voice recognition accuracy.
- Attendance trend visualizations.
- Automated low-attendance notifications.
- Advanced analytics for teachers and administrators.
- Improved mobile responsiveness.

## 👨‍💻 Author

**Ankur Dutta**

AI Engineer | GenAI Enthusiast | Software Developer

- GitHub: [GitHub Profile](https://github.com/AnkurDuttaHQ)
- Live Project: [SnapClass](https://snapclass-mainq.streamlit.app/)

## 📄 License

This project is currently distributed without an explicitly specified open-source license. Add a LICENSE file before granting others permission to reuse, modify, or distribute the code.

---

<p align="center">
  <strong>SnapClass — Making Attendance Smarter with AI.</strong>
</p>
