# CampusPulse-AI

### AI-Powered Campus Issue Intelligence & Resolution Platform

**Making Every Campus Voice Count.**

CampusPulse AI is a centralized campus helpdesk platform designed to simplify complaint reporting, streamline issue management, and improve communication between students, department staff, and administrators.

The platform aims to transform traditional manual complaint systems into a smarter, transparent, and organized digital experience with AI-assisted issue analysis.

---

## 📌 Overview

In educational institutions, issues related to classrooms, laboratories, Wi-Fi, hostels, transportation, and campus facilities are often reported through informal channels, making it difficult to track complaints and ensure timely resolution.

CampusPulse AI provides a centralized platform where students can report issues, staff can manage assigned complaints, and administrators can monitor campus-wide activities.

## ✨ Key Features

### 👨‍🎓 Student Portal
- Secure student registration and login.
- Submit campus complaints with descriptions and attachments.
- Select complaint categories and campus locations.
- Track complaint status and history.
- Receive complaint-related notifications.
- Provide feedback on resolved issues.

### 👨‍💼 Department Staff Portal
- View assigned complaints.
- Accept or reject assigned issues with reasons.
- Update complaint progress and status.
- Add resolution notes and supporting proof.
- Manage assigned tasks efficiently.

### 🛡️ Admin Portal
- Centralized complaint monitoring.
- Manage students, staff, and departments.
- Assign and reassign complaints.
- Monitor escalated complaints.
- View complaint analytics and campus issue trends.
- Monitor resolution progress.

## 🤖 AI-Powered Intelligence

CampusPulse AI is designed to incorporate specialized AI capabilities for smarter complaint management.

| AI Capability | Purpose |
|---|---|
| Complaint Classification | Identify complaint categories automatically. |
| Priority Detection | Recommend priority based on issue severity. |
| Duplicate Detection | Identify potentially similar complaints. |
| Department Recommendation | Suggest the appropriate department. |
| Resolution Assistance | Recommend possible solutions using previous cases. |

AI-generated recommendations are intended to assist administrators and staff in making better decisions.

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React.js, Vite |
| Styling | Tailwind CSS |
| Backend | Python, Flask |
| Authentication | JWT, Google Sign-In |
| AI Orchestration | LangGraph |
| LLM Integration | Groq API |
| AI Similarity | Sentence Transformers |
| Database | MongoDB (planned integration) |
| Charts | Recharts |
| Maps | Leaflet |
| Animations | Framer Motion |
| API Documentation | Swagger / OpenAPI |

## 🏗️ System Architecture

```text
             STUDENT
                |
                v
          React Frontend
                |
                v
          Flask REST API
                |
        Authentication & RBAC
                |
                v
         Application Services
                |
        +-------+--------+
        |                |
        v                v
   Complaint          AI Analysis
   Management         (Planned/
        |              Integrated)
        |                |
        +-------+--------+
                |
                v
          Data Repository
                |
                v
          MongoDB
         (Phase 3)
```

## 🔄 Complaint Management Workflow

```text
Student Reports an Issue
          |
          v
Complaint Submission
          |
          v
AI-Assisted Analysis
          |
          v
Category & Priority Identification
          |
          v
Admin Reviews and Assigns
          |
          v
Department Staff Handles Issue
          |
          v
Resolution & Status Update
          |
          v
Student Feedback
          |
          v
Complaint Closure
```

## 🔐 Security Features

- JWT-based authentication.
- Role-Based Access Control (RBAC).
- Secure password hashing.
- Protected API endpoints.
- Role-specific access permissions.
- Complaint ownership validation.
- Environment-based secret management.
- File upload validation.

## 📂 Project Structure

```text
CampusPulse-AI/
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── controllers/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── middleware/
│   │   ├── ai/
│   │   └── utils/
│   ├── tests/
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   └── assets/
│   ├── package.json
│   └── .env.example
│
└── README.md
```

*Note: Adjust the structure to match the actual repository.*

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.11+
- Node.js
- npm
- Git

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
cd CampusPulse-AI
```

### 2. Backend Setup

```powershell
cd backend

python -m venv .venv

.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

Create a `.env` file inside the backend directory using `.env.example` as a reference.

Start the backend:

```powershell
python run.py
```

Backend URL: `http://127.0.0.1:5000`

API Documentation: `http://127.0.0.1:5000/api/docs`

### 3. Frontend Setup

Open a new terminal:

```powershell
cd frontend

npm install
```

Create a `.env` file:

```env
VITE_API_BASE_URL=http://127.0.0.1:5000/api
```

Start the frontend:

```powershell
npm run dev
```

Frontend URL: `http://localhost:5173`

## 🌍 Real-World Applications

- Engineering colleges and universities.
- Educational institutions and campuses.
- Hostel and residential facility management.
- Laboratory and classroom maintenance.
- Campus administration and facility management.

## 🚀 Future Enhancements

- Complete MongoDB integration.
- Advanced multi-agent AI workflows.
- Real-time notifications.
- Mobile application support.
- Predictive campus issue analytics.
- Multilingual complaint reporting.
- Cloud deployment and scalability.

## 🎯 Project Objective

To build an intelligent and transparent campus issue management ecosystem that simplifies complaint handling, improves accountability, and helps educational institutions deliver better campus services.

## 👩‍💻 Project Details

| Attribute | Details |
|---|---|
| Project | CampusPulse AI |
| Category | AI-Powered Web Application |
| Architecture | Full-Stack Application |
| Frontend | React.js |
| Backend | Flask |
| Primary Focus | Campus Automation & Issue Management |

---

**CampusPulse AI — A Smarter Way to Manage Campus Issues.**
