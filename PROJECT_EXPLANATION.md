# Project Explanation: RoadHealth AI (Pavement Monitoring & Municipal Maintenance Management System)

This document provides a comprehensive explanation of the **RoadHealth AI** repository. It outlines the architecture, tech stacks, directory structure, database models, AI pipelines (including Gemini integration and local fallback edge-density analysis), workflows, and step-by-step execution procedures. This file can be fed directly to an AI to generate a detailed academic, professional, or project report.

---

## 1. Project Overview & Key Features

**RoadHealth AI** (also referenced under the project name **AGRO_BEST** in configuration files) is an enterprise-grade web application designed for municipal corporations, road engineers, field maintenance staff, and citizens. The system automates road distress detection and streamlines the municipal maintenance workflow.

### Core Features
1. **AI-Powered Road Inspection**: Users upload road photographs. The system analyzes the image to classify road condition, calculate a **Pavement Condition Index (PCI)**, and identify specific distress types (e.g., potholes, alligator cracks, surface wear).
2. **Double-Engine AI System**:
   - **Primary Engine**: Uses Google Gemini API (`gemini-3.5-flash`, etc.) to run visual inspection, validate if the image is a road, and return structured JSON reports based on ASTM D6433 standards.
   - **Secondary Engine (Deterministic Local Fallback)**: Runs edge-detection and color profiling locally (using Python Pillow) if the Gemini API is offline. It filters out non-road images (e.g., sky, trees, interior photos) using color thresholding, and estimates distress severity through pixel gradient density.
3. **Role-Based Work Order Lifecycle**: Supports four user roles with distinct dashboard panels:
   - **Citizens**: Report road issues, upload images, track repair status in real-time, and submit contact queries to regional officers.
   - **Field Staff**: Receive tasks, mark progress, log activity updates with photos, upload completion reports, and submit proof of repairs.
   - **Municipal Officers**: Approve/verify staff in their territory, assign maintenance work orders with deadlines and priorities, review completed tasks (approve or send back for correction), and communicate with officers in other municipalities.
   - **Super Admins**: Oversee global system metrics, approve officers across all territories, view audit trails, and manage database records.
4. **Geospatial Road Network Mapping**: Interactive visual map rendering road scan locations color-coded by PCI score (Green for Excellent, Amber for Fair, Red for Poor/Critical).
5. **AI Assistant Chatbot**: A chat dashboard widget allowing users to ask engineering and status questions. The chatbot is context-aware and receives live system statistics (total inspections, critical issue counts, lowest PCI road) in real-time.
6. **PDF Report Exporting**: Automated rendering and styling of pavement assessment cards and reports for printable municipal records.

---

## 2. Technology Stack

The project uses a split-service architecture separating the web interface and business logic from the AI computation.

### Web Application Backend & Frontend
* **Framework**: Laravel 11.x (PHP 8.x)
* **Template Engine**: Laravel Blade
* **Database**: SQLite (configured for local development, easily migratable to MySQL/PostgreSQL via Eloquent)
* **Styles & Theme**: Vanilla CSS (Tailored styling, dark mode elements, glassmorphism designs, responsive layouts)
* **Client-Side Scripts**: Vanilla JavaScript
* **Libraries**:
  * **Leaflet.js & OpenStreetMap**: For interactive geospatial maps.
  * **Chart.js**: For rendering analytics pie charts, gauge meters, and condition trends.
  * **FontAwesome**: For UI icons.

### AI Service (Python Microservice)
* **Framework**: FastAPI (Python 3.x)
* **Server**: Uvicorn (running on port `8001`)
* **Core Libraries**:
  * `google-generativeai`: Official SDK for Google Gemini Models.
  * `pillow` (PIL): For image loading, resizing, color histograms, and local gradient processing.
  * `pydantic`: For request schemas and data verification.
  * `python-dotenv`: Environment configuration management.

---

## 3. Directory Structure & File Index

The repository contains two main modules: the **Laravel Web Application** (root directory) and the **Python API** (`python-api/`).

```text
ROADHEALTH_AI/
│
├── app/                              # Core Laravel Backend Logic
│   ├── Http/
│   │   └── Controllers/
│   │       ├── AIController.php          # Uploads, AI calls, history, dashboard payloads, and chat proxy
│   │       ├── ContactController.php     # Citizen forms and inter-municipal officer dispatches
│   │       ├── MaintenanceController.php # Assigning tasks, updating status, posting progress, and task verification
│   │       ├── NotificationController.php# System notifications read/unread logic
│   │       └── SettingsController.php    # Password changes and user profile updates
│   │
│   └── Models/
│       ├── User.php                      # User entity (roles, status, details, relationships)
│       ├── RoadAnalysis.php              # Road scan logs, PCI score, location, condition, detections
│       ├── MaintenanceTask.php           # Work orders, assignment, priority, status, before/after paths
│       ├── TaskActivity.php              # Logs of task progress updates, photo uploads, status changes
│       └── ContactMessage.php            # Inbox messages (citizen-to-officer, officer-to-officer)
│
├── bootstrap/                        # Laravel bootstrapper
├── config/                           # Configuration files (database, services, session, etc.)
│
├── database/
│   ├── migrations/                   # Database schemas
│   │   ├── 0001_01_01_000000_create_users_table.php
│   │   ├── 2025_05_19_000001_create_road_analyses_table.php
│   │   ├── 2026_05_21_131914_add_role_to_users_table.php
│   │   ├── 2026_05_21_152548_create_maintenance_tasks_table.php
│   │   ├── 2026_05_22_071200_update_tables_for_territory_and_workflow.php
│   │   └── 2026_05_22_164014_create_contact_messages_table.php
│   └── database.sqlite               # Local database storage
│
├── public/                           # Static assets (images, CSS styles, generated files)
│
├── python-api/                       # FastAPI AI Service
│   ├── .env                          # API keys and local configs
│   ├── main.py                       # FastAPI entry point, Gemini client, local analysis algorithms
│   ├── requirements.txt              # Python dependencies
│   └── test_analyze_route.py         # Unit testing for python API endpoints
│
├── resources/
│   └── views/                        # Laravel Blade templates
│       ├── layouts/
│       │   └── app.blade.php             # Core app layout with navigation, sidebar, and scripts
│       ├── partials/
│       │   ├── admin-panel.blade.php     # Admin dashboard content
│       │   ├── officer-panel.blade.php   # Officer dashboard content
│       │   ├── staff-panel.blade.php     # Staff dashboard content
│       │   ├── citizen-panel.blade.php   # Citizen dashboard content
│       │   ├── notification-bell.blade.php
│       │   └── sidebar.blade.php
│       ├── welcome.blade.php             # Main portal landing page
│       ├── upload.blade.php              # Pavement inspection upload interface
│       ├── analysis-result.blade.php     # Detailed scan report page with PCI gauge & defect tables
│       ├── dashboard.blade.php           # Main container view for user dashboards
│       ├── reports.blade.php             # Historical reports list with filters
│       ├── network.blade.php             # Road condition geographic map
│       ├── chat.blade.php                # Fullscreen AI assistant chat panel
│       ├── login.blade.php               # Login page with role selection dropdown
│       ├── register.blade.php            # Registration page with dynamically changing forms
│       ├── pending-verification.blade.php# Awaiting officer/admin approval message
│       ├── contact.blade.php             # Help desk & feedback form
│       └── report-export.blade.php       # Clean visual container for printing assessment reports
│
├── routes/
│   └── web.php                       # HTTP routes mapping endpoints to controller actions
│
├── tests/                            # Feature and unit test assertions
│
├── package.json                      # Frontend dependency configuration
├── composer.json                     # PHP dependency configuration
├── vite.config.js                    # Vite bundler asset config
└── README.md                         # Project documentation overview
```

---

## 4. Database Schema & Data Models

Below are the details of the main entities, database fields, and relationships defined in the migrations and models:

### 1. `User` (Model: [User](file:///d:/LPU%20SEM%206/ROADHEALTH_AI/app/Models/User.php))
Manages identities, roles, and geographical domains.
* **Fields**:
  * `id` (Primary Key)
  * `name`, `email`, `password`, `phone`
  * `role`: String enum (`admin`, `officer`, `staff`, `citizen`)
  * `status`: Approval status (`pending`, `approved`, `rejected`)
  * `territory`, `zone`, `ward`, `area`: Geographical fields used to scope views and permissions.
  * `employee_id`, `department`: Officer and Staff credentials.
  * `government_id_path`, `profile_photo_path`: Documents submitted for verification.
  * `approval_remarks`: Notes left by the approver.
* **Relationships**:
  * `roadAnalyses()`: Has many `RoadAnalysis` records.
  * `maintenanceTasks()`: Has many `MaintenanceTask` (assigned tasks).

### 2. `RoadAnalysis` (Model: [RoadAnalysis](file:///d:/LPU%20SEM%206/ROADHEALTH_AI/app/Models/RoadAnalysis.php))
Represents an individual road pavement scan/inspection record.
* **Fields**:
  * `id` (Primary Key)
  * `scan_id`: Unique human-readable formatted string (e.g., `#RH-2026-0004`).
  * `image_path`: Path to the uploaded photo on local public disk storage.
  * `original_filename`: Filename submitted by the client.
  * `location`: Plain-text street address or landmark.
  * `latitude`, `longitude`: Geospatial decimal coordinates.
  * `condition`: Evaluated state (`Excellent`, `Good`, `Fair`, `Poor`, `Critical`, `Invalid`).
  * `pci_score`: Integer (0-100) pavement condition rating.
  * `severity`: Distressed severity (`None`, `Low`, `Medium`, `High`).
  * `recommended_action`: Remediation strategy text.
  * `total_defects`: Total count of distress spots identified.
  * `detections`: Array cast database field containing JSON detections (label, confidence, count).
  * `api_mode`: Identifies whether processed in `"live"` (Gemini API) or `"local fallback"` mode.
  * `is_registered`: Boolean flag; `true` if a citizen has submitted this analysis as an official complaint.
  * `title`, `landmark`, `remarks`: Supplementary metadata provided when escalations occur.
  * `user_id`: Links back to the uploading `User` (null if guest/anonymous upload).
  * `territory`, `zone`, `ward`, `area`: Captured locations.
* **Relationships**:
  * `user()`: Belongs to a `User`.
  * `maintenanceTask()`: Has one `MaintenanceTask`.

### 3. `MaintenanceTask` (Model: [MaintenanceTask](file:///d:/LPU%20SEM%206/ROADHEALTH_AI/app/Models/MaintenanceTask.php))
Acts as a municipal work order linking a reported issue to maintenance personnel.
* **Fields**:
  * `id` (Primary Key)
  * `road_analysis_id`: Foreign key referencing the road scan.
  * `assigned_to`: Foreign key referencing the assigned field worker (staff).
  * `assigned_by`: Foreign key referencing the assigning supervisor (officer/admin).
  * `priority`: Task urgency level (`emergency`, `high`, `medium`, `low`).
  * `status`: Workflow phase (`assigned`, `started`, `paused`, `completed`, `correction`, `approved`).
  * `deadline`: Scheduled completion target date.
  * `before_image_path`, `after_image_path`, `proof_document_path`: Images and document files confirming field work.
  * `repair_notes`, `completion_report`: Log notes written by the staff.
  * `officer_remarks`: Evaluation feedback provided by the supervising officer.
  * `started_at`, `paused_at`, `completed_at`: Workflow execution timestamps.
* **Relationships**:
  * `roadAnalysis()`: Belongs to `RoadAnalysis`.
  * `assignedStaff()`: Belongs to `User` (field worker).
  * `assignedBy()`: Belongs to `User` (supervisor).
  * `taskActivities()`: Has many audit logs (`TaskActivity`).

### 4. `TaskActivity` (Model: [TaskActivity](file:///d:/LPU%20SEM%206/ROADHEALTH_AI/app/Models/TaskActivity.php))
Stores a chronological timeline (audit log) of a maintenance task's progress.
* **Fields**:
  * `id` (Primary Key)
  * `maintenance_task_id`: References the parent `MaintenanceTask`.
  * `user_id`: References the logging user.
  * `action`: Action keyword (e.g. `assigned`, `started`, `progress_update`, `completed`, `approved`, `correction`).
  * `description`: Audit trace text.
  * `image_path`: Optional update attachment (e.g. intermediate excavation or asphalt paving photos).

### 5. `ContactMessage` (Model: [ContactMessage](file:///d:/LPU%20SEM%206/ROADHEALTH_AI/app/Models/ContactMessage.php))
Enables citizen feedback routing and inter-municipal officer messaging.
* **Fields**:
  * `id`, `sender_id`
  * `name`, `email`, `phone`, `subject`, `message`
  * `territory`: Recipient territory.
  * `type`: Message category (`citizen_to_officer`, `officer_to_officer`).
  * `sender_territory`: Sender's location.
  * `status`: Message status (`pending`, `replied`).
  * `reply`, `replied_by`, `replied_at`: Response metadata.

---

## 5. AI Processing & Local Fallback Heuristics

The Python microservice (`python-api/main.py`) acts as the smart engine. It is designed to work both connected and offline.

### Route 1: `POST /analyze`
Invoked by the Laravel backend, receiving the raw image.

```mermaid
graph TD
    A[Image Uploaded] --> B{Call Gemini API?}
    B -->|Success| C[Generate structured JSON report via Gemini 1.5 Flash]
    B -->|Failure / No Key| D[Trigger Deterministic Local Fallback Engine]
    C --> E[Calculate total defects, append 'mode: live', return to Laravel]
    D --> F[Run Color Profiling check validation]
    F -->|Invalid Road Profile| G[Return 'Invalid' condition, reason, score = 0]
    F -->|Valid Road Profile| H[Run Grayscale Pixel Gradient/Edge Density analysis]
    H --> I[Estimate PCI score & assign condition category]
    I --> J[Map to standard ASTM recommended repairs & mock defects list]
    J --> K[Append 'mode: local fallback', return to Laravel]
    E --> L[Laravel saves to DB & renders report]
    G --> L
    K --> L
```

#### The Validation Algorithm (Pavement Profiling)
To prevent users from uploading spam (e.g., animal photos, screenshots of documents, landscapes) when offline, the local fallback engine validates image content:
1. **Grid Sampling**: Samples a grid of pixels to keep execution swift.
2. **Color Filtering**: Checks the saturation and RGB values:
   * **Neutral tones** (gray, dark gray, concrete white) + **earth tones** (beige, concrete brown) are classified as pavement-like.
   * Highly saturated colors (saturation > 45) indicate synthetic images and trigger rejection.
   * Large amounts of **Green** (g > r + 15) indicate foliage, rejecting the image.
   * Large amounts of **Blue** (b > r + 15) indicate sky/water, rejecting the image.
   * Flat grayscale standard deviation (< 3.0) indicates a document scan or artificial gradient, rejecting it.
3. If the pavement matching score is less than `0.50` (or fails another threshold), it flags it as `"Invalid"` and aborts.

#### The Analysis Algorithm (Edge Density)
For valid pavement surfaces, the algorithm scans pixel differences horizontally and vertically to compute a relative gradient:
$$\text{gradient} = |P_{(x,y)} - P_{(x+1,y)}| + |P_{(x,y)} - P_{(x,y+1)}|$$
* Edge pixels are flagged if their difference exceeds a threshold of `18`.
* **Edge Density** is calculated as: $\frac{\text{Edge Pixels}}{\text{Total Grid Samples}}$
* The condition and PCI are mapped based on this density:
  * **Edge Density > 0.22**: Condition **Critical** (PCI: 5 to 34), severity **High**. Recommended: *Full reconstruction*.
  * **Edge Density > 0.12**: Condition **Poor** (PCI: 35 to 54), severity **High**. Recommended: *Mill and overlay, fill potholes*.
  * **Edge Density > 0.06**: Condition **Fair** (PCI: 55 to 74), severity **Medium**. Recommended: *Rubberized joint seal and slurry seal*.
  * **Edge Density > 0.025**: Condition **Good** (PCI: 75 to 89), severity **Low**. Recommended: *Minor crack sealing*.
  * **Edge Density <= 0.025**: Condition **Excellent** (PCI: 90 to 100), severity **None**. Recommended: *Routine visual monitoring*.

---

## 6. System Workflows

The web application coordinates operations across roles in a structured pipeline.

### Workflow A: Registration & Territorial Scoping
1. A user signs up. If the role is **Citizen**, they are auto-approved and can immediately post uploads and check reports.
2. If the role is **Officer** or **Staff**, they must upload their Government ID, Profile Picture, and input their Municipal Employee ID & Department. Their account is locked in a `pending` state.
3. An **Admin** views the global dashboard, inspects pending **Officers**, and either approves or rejects them.
4. Once an **Officer** is approved, they can view the dashboard for their specific municipal **Territory** (e.g. *Mumbai*, *Delhi*).
5. The approved **Officer** inspects pending **Staff** applications belonging to their same territory, approving or rejecting them.

```text
[Citizen] ──────────► Auto-Approved (Global Access)
[Admin] ────────────► Approves Officers (Global Admin Level)
[Officer] ──────────► Approves Staff (Scoped to Territory)
```

### Workflow B: Work Order Lifecycle (Municipal Repair Cycle)
1. **Reporting**: A citizen uploads a road image, which is analyzed by the AI service. If the road is bad (PCI < 75), the citizen has the option to click "Register Problem", providing a title, landmark, and remarks.
2. **Assignment**: The issue appears on the Territory Officer's dashboard under "Unassigned Complaints". The Officer selects a localized approved field worker (Staff) and assigns the task, setting a priority and deadline.
3. **Execution**:
   * The assigned **Staff** member logs in, views their task board (sorted by priority), and clicks **Start Work** (status changes from `assigned` to `started`).
   * They can post intermediate progress updates, detailing current activities (like excavation, aggregate filling) and attaching progress photos.
   * If interrupted, they can mark it as **Paused**.
4. **Submitting Proof**: When done, the Staff changes the status to **Completed**, uploading a mandatory **After Image** of the repaired road, writing a completion report, and uploading optional expense/quality documentation.
5. **Verification & Audit**: The **Officer** inspects the completed work order details, viewing the side-by-side "Before" and "After" images.
   * If satisfied, they mark it **Approved** (Work order is officially resolved).
   * If the repair is subpar, they mark it **Correction** and write feedback. The task goes back to the Staff worker's queue to be redone.
6. **Citizen Notification**: Database-triggered notifications are dispatched during every transition, keeping both the assigning Officer and reporting Citizen informed.

```text
[Report Analysis] ➔ [Register Complaint] ➔ [Assign Staff] ➔ [Start Task] ➔ [Post Progress Updates] ➔ [Complete Task & Upload Proof] ➔ [Officer Audit & Verification] ➔ [Approve & Close / Send back for Correction]
```

---

## 7. Configuration & Environment Setup

Below are instructions for setting up the local development environment for the web application and the Python AI API.

### Prerequisites
* PHP >= 8.2 with sqlite, mbstring, XML, and curl extensions.
* Composer (PHP Package Manager)
* Node.js & npm (for compiling frontend assets)
* Python >= 3.9
* pip (Python package installer)

### Step-by-Step Backend Setup (Laravel)
1. Navigate to the project root directory.
2. Install Composer dependencies:
   ```bash
   composer install
   ```
3. Set up the environment file. Duplicate `.env.example` as `.env`:
   ```bash
   cp .env.example .env
   ```
4. Generate the Laravel application key:
   ```bash
   php artisan key:generate
   ```
5. Configure the database. In `.env`, locate the database section and configure SQLite:
   ```env
   DB_CONNECTION=sqlite
   # Leave DB_DATABASE empty for Laravel 11 to default to database/database.sqlite
   ```
6. Create the empty SQLite file:
   ```bash
   # Linux/macOS
   touch database/database.sqlite
   # Windows (PowerShell)
   New-Item -Path database/database.sqlite -ItemType File
   ```
7. Run the migrations to build the tables:
   ```bash
   php artisan migrate
   ```
8. Link public storage so uploaded photos can be displayed on the website:
   ```bash
   php artisan storage:link
   ```
9. Install and compile frontend assets:
   ```bash
   npm install
   npm run build
   ```
10. Start the PHP local development server:
    ```bash
    php artisan serve
    ```
    *The web application will run at `http://127.0.0.1:8000`.*

### Step-by-Step AI Service Setup (FastAPI)
1. Open a new terminal and navigate to the `python-api` folder:
   ```bash
   cd python-api
   ```
2. Create and activate a virtual environment:
   ```bash
   # Windows (PowerShell)
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   
   # Linux/macOS
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install the dependencies listed in `requirements.txt`:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up the python environment file. Duplicate the `.env` file or create one inside `python-api/` containing your Google Gemini API Key:
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key_here
   ```
5. Start the API server using Uvicorn:
   ```bash
   python main.py
   ```
   *The FastAPI server will run on `http://127.0.0.1:8001`.*

---

## 8. Conclusion

**RoadHealth AI** is a modular, double-engine software system that merges state-of-the-art Generative AI with a robust local fallback image analysis system. By mapping this logic directly into a collaborative municipal workflow (Citizen ➔ Officer ➔ Staff), it bridges the gap between automated inspection and administrative action, ensuring road safety and efficient infrastructure management.
