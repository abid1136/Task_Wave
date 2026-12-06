import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically compute and print exact 'Page X of Y' 
    along with running professional enterprise headers and footers.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber > 1:
            self.saveState()
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor("#475569"))
            # Running header
            self.drawString(54, 750, "TASKWAVE ENTERPRISE — SYSTEM & MODULE SPECIFICATION REPORT")
            self.setFont("Helvetica", 8)
            self.drawRightString(612 - 54, 750, "Operational Impact & Module Guide")
            self.setStrokeColor(colors.HexColor("#cbd5e1"))
            self.setLineWidth(0.75)
            self.line(54, 742, 612 - 54, 742)

            # Running footer
            self.line(54, 45, 612 - 54, 45)
            self.drawString(54, 32, "TaskWave Unified Workforce Management Suite • https://github.com/laweeza786/MiniProjectTaskwave")
            self.drawRightString(612 - 54, 32, f"Page {self._pageNumber} of {page_count}")
            self.restoreState()


def build_pdf_report(output_filename):
    doc = SimpleDocTemplate(
        output_filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Color Palette
    PRIMARY = colors.HexColor("#0f172a")      # Slate 900
    ACCENT = colors.HexColor("#2563eb")       # Blue 600
    DARK_TEXT = colors.HexColor("#1e293b")    # Slate 800
    MUTED_TEXT = colors.HexColor("#475569")   # Slate 600
    LIGHT_BG = colors.HexColor("#f8fafc")     # Slate 50
    BORDER_COLOR = colors.HexColor("#e2e8f0") # Slate 200
    TAG_BG = colors.HexColor("#eff6ff")       # Blue 50
    SUCCESS_TEXT = colors.HexColor("#15803d") # Green 700

    # Custom Typography Styles
    styles.add(ParagraphStyle(
        name='CoverDocTitle',
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=32,
        textColor=PRIMARY,
        spaceAfter=8
    ))
    styles.add(ParagraphStyle(
        name='CoverSubtitle',
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=18,
        textColor=ACCENT,
        spaceAfter=15
    ))
    styles.add(ParagraphStyle(
        name='CoverDesc',
        fontName='Helvetica',
        fontSize=10,
        leading=15,
        textColor=MUTED_TEXT,
        spaceAfter=20
    ))
    styles.add(ParagraphStyle(
        name='SectionHeader',
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=20,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        name='ModuleTitle',
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=ACCENT,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        name='SubModuleTitle',
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=13,
        textColor=DARK_TEXT,
        spaceBefore=5,
        spaceAfter=2,
        keepWithNext=True
    ))
    styles.add(ParagraphStyle(
        name='BodyCustom',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12.5,
        textColor=DARK_TEXT,
        spaceAfter=5
    ))
    styles.add(ParagraphStyle(
        name='BulletCustom',
        fontName='Helvetica',
        fontSize=8.5,
        leading=12.5,
        textColor=DARK_TEXT,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name='BenefitText',
        fontName='Helvetica-Oblique',
        fontSize=8.5,
        leading=12.5,
        textColor=SUCCESS_TEXT,
        leftIndent=12,
        spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        name='TableHeader',
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white
    ))
    styles.add(ParagraphStyle(
        name='TableCell',
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=DARK_TEXT
    ))
    styles.add(ParagraphStyle(
        name='TableCellBold',
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=11,
        textColor=PRIMARY
    ))

    story = []

    # ==========================================
    # COVER PAGE / TITLE BLOCK
    # ==========================================
    story.append(Spacer(1, 15))
    story.append(Paragraph("TaskWave Enterprise Platform", styles['CoverDocTitle']))
    story.append(Paragraph("Comprehensive System & Module Specification Report", styles['CoverSubtitle']))
    story.append(Paragraph(
        "A Granular, Line-by-Line Technical and Operational Analysis of Every Feature, Component, "
        "and Workflow — Explaining Exactly How TaskWave Drives Efficiency, Eliminates Friction, "
        "and Empowers Companies and Organizations.",
        styles['CoverDesc']
    ))
    story.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceBefore=0, spaceAfter=15))

    # Meta Information Box
    meta_data = [
        [
            Paragraph("<b>Software Name:</b> TaskWave", styles['TableCell']),
            Paragraph("<b>Architecture:</b> Django 4.2/5.0 LTS + Python 3.11", styles['TableCell'])
        ],
        [
            Paragraph("<b>Target Audience:</b> Enterprises, Startups, NGOs, Govt Agencies", styles['TableCell']),
            Paragraph("<b>Database Engine:</b> MySQL 8.0 / PostgreSQL / SQLite", styles['TableCell'])
        ],
        [
            Paragraph("<b>Deployment Model:</b> On-Premise / Private Cloud (Self-Hosted)", styles['TableCell']),
            Paragraph("<b>Source Control:</b> GitHub (Main Branch Synced)", styles['TableCell'])
        ]
    ]
    t_meta = Table(meta_data, colWidths=[250, 254])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), LIGHT_BG),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 15))

    # ==========================================
    # EXECUTIVE VALUE & PROBLEM STATEMENT
    # ==========================================
    story.append(Paragraph("1. Executive Summary & Purpose of the Platform", styles['SectionHeader']))
    story.append(Paragraph(
        "Modern companies struggle with severe <b>'SaaS Tool Sprawl'</b>. Organizations routinely pay for separate licenses "
        "for task tracking (Jira/Asana), real-time messaging (Slack/Teams), video conferencing (Zoom/Google Meet), "
        "document storage (Google Drive/Dropbox), employee timesheets, and BI analytics tools. "
        "This fragmentation creates 4 catastrophic business liabilities:",
        styles['BodyCustom']
    ))
    story.append(Paragraph("• <b>Cost Inefficiencies:</b> Companies pay $40–$120 per user per month across 5+ disconnected SaaS tools.", styles['BulletCustom']))
    story.append(Paragraph("• <b>Context Switching & Productivity Drain:</b> Employees lose up to 30% of their workday switching between fragmented interfaces.", styles['BulletCustom']))
    story.append(Paragraph("• <b>Information Silos:</b> Executives lack a single source of truth; project progress and labor hours do not correlate with financial analytics.", styles['BulletCustom']))
    story.append(Paragraph("• <b>Security & Compliance Leaks:</b> Terminating an employee requires revoking credentials across dozens of portals, creating data theft risks.", styles['BulletCustom']))
    story.append(Paragraph(
        "<b>How TaskWave Solves This:</b> TaskWave provides an owned, unified, end-to-end operational hub where task management, "
        "video conferencing, instant messaging, departmental tracking, overtime compliance, reporting, and audit logs "
        "live under one authenticated roof with zero recurring per-seat fees.",
        styles['BodyCustom']
    ))
    story.append(Spacer(1, 10))

    # ==========================================
    # LINE-BY-LINE MODULE BREAKDOWN
    # ==========================================
    story.append(Paragraph("2. In-Depth Line-by-Line Module Breakdown", styles['SectionHeader']))
    story.append(Paragraph(
        "The following section examines every single module of TaskWave in meticulous detail—from macro workflows "
        "down to the smallest toggle, button, and database model—articulating the precise operational advantage it delivers to the enterprise.",
        styles['BodyCustom']
    ))
    story.append(Spacer(1, 8))

    # --- MODULE 1 ---
    story.append(Paragraph("Module 1: Authentication & Access Control (apps/accounts/ & apps/users/)", styles['ModuleTitle']))
    m1_items = [
        ("Login Screen & Authentication Engine",
         "Supports email/username authentication with Argon2/PBKDF2 encryption. Features 'Remember Me' persistent sessions and responsive error handling.",
         "Prevents brute force credential attacks and guarantees secure entry for internal personnel."),
        ("Password Visibility Eye Toggle",
         "Interactive UI toggle allowing users to verify entered characters before submission.",
         "Reduces login friction, cuts down on failed login lockouts, and eliminates IT helpdesk password tickets."),
        ("OAuth 2.0 SSO Hub (oauth_sso_picker.html)",
         "Direct integration gateway for Google, Microsoft Azure AD, and GitHub Single Sign-On.",
         "Enables seamless one-click corporate login, eliminates password fatigue, and centralizes identity management."),
        ("Password Reset & Self-Service (change_password.html)",
         "Secure verification flow for updating passwords with complexity requirements.",
         "Ensures compliance with corporate security policies (SOC2/ISO27001) without requiring admin intervention."),
        ("Role-Based Access Control (RBAC)",
         "Multi-tier permission hierarchy: Super Admin, Project Manager, Team Lead, Member, and Auditor.",
         "Prevents unauthorized data tampering; developers cannot alter budgets, and external auditors cannot alter code tasks."),
        ("User Profile Management (profile.html)",
         "Detailed profile cards with avatar upload, department assignment, job title, emergency contacts, and bio.",
         "Serves as an internal company directory, accelerating cross-team introductions and emergency HR communication.")
    ]
    for sub, desc, ben in m1_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 2 ---
    story.append(Paragraph("Module 2: Executive Command Dashboard (apps/core/)", styles['ModuleTitle']))
    m2_items = [
        ("High-Level KPI Stat Cards",
         "Four prominent metric cards displaying Total Tasks, Completed Tasks, Pending Tasks, and Active Team Members with trend comparisons.",
         "Provides C-suite executives and managers an instant 5-second pulse check of company-wide productivity."),
        ("Real-time Task Completion Progress Bars",
         "Dynamic calculation showing percentage completion against current quarterly and monthly goals.",
         "Ensures sprint deadlines are respected and visualizes delivery capacity at a glance."),
        ("Recent Activity Stream",
         "Chronological feed recording every task created, file uploaded, member added, or project updated.",
         "Maintains complete operational transparency and prevents duplicate work across distributed teams."),
        ("Urgent Deadlines Panel",
         "Automated filter highlighting tasks expiring within the next 24 to 48 hours.",
         "Prevents critical deliverable misses and alerts project managers to take immediate proactive mitigation steps."),
        ("Quick-Action Launcher Bar",
         "Global top action shortcuts to immediately create tasks, schedule meetings, or invite members.",
         "Saves seconds on every daily action, compounding into hours of regained organizational velocity.")
    ]
    for sub, desc, ben in m2_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 3 ---
    story.append(Paragraph("Module 3: Project Lifecycle Management (apps/projects/)", styles['ModuleTitle']))
    m3_items = [
        ("Project Scoping & Creation (project_form.html)",
         "Captures Project Name, Client/Organization, Department, Priority, Start/End Dates, Budget, and Project Manager.",
         "Ensures formal project initiation, budget accountability, and clear leadership designation from day one."),
        ("Multi-Status Project Filtering",
         "Filters projects by Planning, In Progress, Review, On Hold, and Completed states.",
         "Enables PMOs (Project Management Offices) to manage hundreds of simultaneous client projects without clutter."),
        ("Weighted Progress Engine",
         "Dynamic algorithm calculating true project progress percentage derived from completed child tasks and subtasks.",
         "Eliminates subjective progress guessing ('I think we are 80% done'); delivers mathematically precise status."),
        ("Budget & Labor Burn Tracking",
         "Tracks allocated budget versus actual hours logged by contributors.",
         "Prevents project cost overruns and protects organizational profit margins on fixed-bid contracts."),
        ("Project Archival & Soft Deletion",
         "Safely archives finished projects while retaining all historic logs, tasks, and files for future auditing.",
         "Ensures regulatory record retention compliance while keeping active team workspaces decluttered.")
    ]
    for sub, desc, ben in m3_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 4 ---
    story.append(Paragraph("Module 4: Task Orchestration & Agile Kanban (apps/tasks/)", styles['ModuleTitle']))
    m4_items = [
        ("Structured Task List View (task_list.html)",
         "Tabular interface supporting instant search, multi-column sorting, and pagination across thousands of tasks.",
         "Allows managers to audit workloads, reassign tasks, and review status across massive enterprise backlogs."),
        ("Interactive Drag-and-Drop Kanban Board (kanban_board.html)",
         "Visual workflow boards split into To Do, In Progress, Review, and Completed columns. Dragging updates state via AJAX.",
         "Empowers agile and scrum teams with intuitive sprint tracking, reducing standup meeting times by 50%."),
        ("Task Priority Classification",
         "Categorizes tasks into Urgent, High, Medium, and Low with visual color badges.",
         "Guarantees that engineers and specialists always tackle mission-critical blockers before secondary tasks."),
        ("Detailed Task Modals & Subtask Checklists (task_detail.html)",
         "Breaks down complex deliverables into granular bite-sized sub-deliverables with individual check-off states.",
         "Prevents forgotten requirements and ensures thorough quality assurance before task completion."),
        ("Threaded Task Comments & Attachments",
         "In-context discussion threads directly underneath each task description with drag-and-drop file upload.",
         "Stops fragmented conversations across email and Slack; all context stays permanently attached to the deliverable.")
    ]
    for sub, desc, ben in m4_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 5 ---
    story.append(Paragraph("Module 5: Analytics & Business Intelligence (apps/analytics/)", styles['ModuleTitle']))
    m5_items = [
        ("Dynamic Date Range Filter Dropdowns",
         "Allows switching aggregations between Last 7 Days, Last 30 Days, This Month, This Year, and All Time.",
         "Provides both micro-level sprint evaluations and macro-level annual executive performance reviews."),
        ("Clickable Interactive KPI Cards",
         "Stat cards (Total Tasks, Completed, Pending, Active Members, Active Projects) linked directly to filtered registries.",
         "Enables instant exploratory drill-down from an executive aggregate down to individual responsible assignees."),
        ("Task Completion Velocity Trendline (Chart.js)",
         "Interactive dual-line chart comparing assigned tasks against completed tasks over time.",
         "Reveals team throughput velocity, identifies operational bottlenecks, and assists in realistic sprint forecasting."),
        ("Status Distribution Donut Chart",
         "Visual breakdown of completed, in-progress, to-do, review, and overdue task ratios.",
         "Instantly flags systemic delays if overdue and review proportions exceed healthy thresholds."),
        ("Tasks by Department Distribution Bar Chart",
         "Compares volume of work distributed across Engineering, Design, QA, Marketing, and Operations.",
         "Prevents organizational burn-out by balancing workloads between over-burdened and under-utilized teams."),
        ("Top Performing Members Leaderboard",
         "Ranks team members based on verified completed tasks and velocity metrics.",
         "Provides objective, bias-free data for employee appraisals, quarterly promotions, and merit bonuses.")
    ]
    for sub, desc, ben in m5_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 6 ---
    story.append(Paragraph("Module 6: Comprehensive Reporting Engine (apps/reports/)", styles['ModuleTitle']))
    m6_items = [
        ("Category Navigation Tabs (Overview, Tasks, Members, Projects, Departments, Overtime)",
         "Dedicated analytical tabs allowing immediate switching between different operational dimensions.",
         "Consolidates what previously required 6 separate reporting tools into one unified navigation bar."),
        ("Live Multi-Attribute Filtering Sidebar",
         "Slices reports simultaneously by date range, specific project, department, member, and status with a Reset button.",
         "Allows project managers to generate custom ad-hoc reports in 5 seconds for demanding clients or auditors."),
        ("One-Click CSV Export Endpoints (/reports/export/*)",
         "Direct streaming export of Tasks, Projects, Members, and Overtime logs into clean RFC-compliant CSV files.",
         "Enables immediate integration with corporate ERPs (SAP/Oracle), financial models, and external business tools."),
        ("Interactive Report Scheduler Modal",
         "Allows administrators to schedule automated report generation delivered directly to stakeholder email inboxes.",
         "Automates executive status delivery and eliminates the need for manual Friday afternoon status compilation."),
        ("Print-Optimized Executive Stylesheet",
         "Dedicated CSS media query formatting tables and charts for physical boardroom distribution or PDF rendering.",
         "Produces polished, professional presentation handouts for executive board meetings.")
    ]
    for sub, desc, ben in m6_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 7 ---
    story.append(Paragraph("Module 7: Video Meetings & Virtual Collaboration (apps/meetings/)", styles['ModuleTitle']))
    m7_items = [
        ("Instant Meeting Room Launcher (/meetings/instant/)",
         "Zero-click instant room creator generating a secure room token and redirecting the host immediately.",
         "Eliminates meeting preparation delays; allows team members discussing a problem to hop on a video call instantly."),
        ("Scheduled Meetings with Agenda & Participant Invites",
         "Formal scheduling interface specifying start time, duration, agenda notes, and invited team members.",
         "Promotes structured meeting hygiene, ensures agendas are set in advance, and syncs automatically with calendars."),
        ("Context-Aware Dynamic Meeting Views",
         "Dynamically labels the meeting interface as 'Upcoming Meetings' (with Join buttons) or 'Completed Meetings' (with View summary buttons).",
         "Prevents confusion between active video calls and past meeting minutes."),
        ("In-Room Collaboration Tools (Screen Share, Record, Raise Hand)",
         "Full WebRTC audio/video toolset including high-definition screen presentation, recording signals, and queueing hand-raises.",
         "Replaces standalone subscriptions to Zoom or Google Meet, saving thousands of dollars annually."),
        ("Live Participant Roster with Instant Search & Moderation",
         "Side drawer showing all attendees, their connection status, with host controls to mute microphones or disable cameras.",
         "Ensures orderly corporate presentations, prevents audio feedback, and prevents meeting disruptions."),
        ("In-Meeting Live Chat Tab",
         "Integrated chat window within the video room for pasting links, documentation, and technical snippets.",
         "Maintains conversation flow during presentations without interrupting speaker audio.")
    ]
    for sub, desc, ben in m7_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 8 ---
    story.append(Paragraph("Module 8: Real-Time Team Messaging (apps/messaging/)", styles['ModuleTitle']))
    m8_items = [
        ("Direct 1-on-1 Chats & Departmental Channels (inbox.html)",
         "Dedicated messaging hub supporting private conversations and group channels organized by topic or project.",
         "Replaces external commercial chat tools (Slack/Teams) with a secure, self-hosted corporate messaging service."),
        ("Live Database Persistence (No Dummy Mock Data)",
         "Production database messaging schema with sender/recipient foreign keys, message bodies, timestamps, and read receipts.",
         "Guarantees that communications are preserved indefinitely for institutional memory and compliance reviews."),
        ("Live Contact & Channel Search",
         "Instant client-side filter allowing users to find colleagues by name, role, or department in milliseconds.",
         "Accelerates internal networking and helps new hires locate cross-functional specialists immediately."),
        ("Global Navbar Unread Counter Synchronization",
         "Dynamic badge in the top navigation bar updating automatically whenever new messages are delivered.",
         "Ensures critical operational messages are never missed while employees are working in other modules.")
    ]
    for sub, desc, ben in m8_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 9 ---
    story.append(Paragraph("Module 9: Smart Notification Center (apps/notifications/)", styles['ModuleTitle']))
    m9_items = [
        ("Granular Category Filter Tabs (All, Tasks, Projects, Messages, System, Mentions)",
         "Categorizes incoming system events into dedicated streams with unread badge counters.",
         "Prevents notification fatigue by allowing employees to prioritize direct @mentions over general updates."),
        ("Global 'Mark All as Read' Action",
         "Single-click batch update clearing all pending notification badges across the entire platform.",
         "Maintains an uncluttered workspace and lets users reset their inbox status at the start or end of the workday."),
        ("Contextual Click-Through Links",
         "Clicking any notification navigates directly to the exact task, project, comment, or meeting referenced.",
         "Cuts out manual hunting through project folders; delivers one-click context access."),
        ("Notification Preferences Drawer (preferences.html)",
         "User toggles to selectively enable or disable email digests versus in-app alerts per notification category.",
         "Respects employee work-life balance and prevents company email servers from being flooded with notifications.")
    ]
    for sub, desc, ben in m9_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 10 ---
    story.append(Paragraph("Module 10: Interactive Shared Calendar (apps/calendar_app/)", styles['ModuleTitle']))
    m10_items = [
        ("Multi-Perspective Views (Month, Week, Day, List)",
         "Integrated FullCalendar engine rendering organizational timelines across multiple zoom levels.",
         "Supports both high-level executive quarterly planning and minute-by-minute daily operational scheduling."),
        ("Multi-Category Color-Coded Event Mapping",
         "Visual differentiation between project release milestones, task due dates, and scheduled video conferences.",
         "Prevents scheduling conflicts, deadline collisions, and overbooking of key personnel."),
        ("Quick-Add Event Modal with Attendee Association",
         "Lightweight popup to schedule events, attach them to specific projects, and notify all tagged participants.",
         "Standardizes corporate event scheduling and synchronizes all team members instantly.")
    ]
    for sub, desc, ben in m10_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 11 ---
    story.append(Paragraph("Module 11: Overtime & Attendance Tracking (apps/overtime/)", styles['ModuleTitle']))
    m11_items = [
        ("Formal Overtime Submission Workflow",
         "Enables employees to log extra hours with date, start time, end time, total hours, linked project, and justification.",
         "Creates a transparent, verifiable audit trail for all non-standard work hours."),
        ("Managerial Approval & Rejection Lifecycle",
         "Supervisors review submitted overtime logs with one-click Approve/Reject buttons and reason feedback.",
         "Prevents unapproved overtime cost creep and ensures that extra hours directly serve priority project deliverables."),
        ("Automated Payroll Integration via Reporting",
         "Aggregates approved overtime hours into the centralized reporting engine for immediate export.",
         "Eliminates hours of manual payroll calculation, prevents human billing error, and ensures labor law compliance.")
    ]
    for sub, desc, ben in m11_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 12 ---
    story.append(Paragraph("Module 12: Department & Hierarchy Governance (apps/departments/)", styles['ModuleTitle']))
    m12_items = [
        ("Organizational Business Unit Directory",
         "Configurable department units (Engineering, Design, QA, Marketing, HR, Finance) with assigned Department Heads.",
         "Structures enterprise reporting lines, establishes accountability, and supports seamless organizational scaling."),
        ("Headcount & Budget Allocation Tracking",
         "Visual metrics displaying total members, active project load, and allocated operational budget per department.",
         "Assists HR and executive leadership in strategic workforce planning and headcount budgeting."),
        ("Department-Specific Task Delegation",
         "Ability to assign entire task packages or projects to specific departments rather than isolated individuals.",
         "Improves cross-functional handoffs between design, development, and quality assurance teams.")
    ]
    for sub, desc, ben in m12_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 13 ---
    story.append(Paragraph("Module 13: Centralized Digital File Management (apps/files/)", styles['ModuleTitle']))
    m13_items = [
        ("MIME-Validated Multi-Category Storage",
         "Secure file storage engine classifying assets into Documents, Spreadsheets, Images, and Compressed Archives.",
         "Protects against malicious executable file uploads while organizing company digital assets centrally."),
        ("Direct Project & Task File Association",
         "Files are permanently linked to their relevant projects and parent tasks.",
         "Stops document loss and ensures that team members always work from the verified latest design or specification."),
        ("File Metadata & Access Governance",
         "Tracks file size, upload timestamp, uploader identity, and download count with role-based access restrictions.",
         "Guarantees compliance with client confidentiality agreements and intellectual property safeguards.")
    ]
    for sub, desc, ben in m13_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 6))

    # --- MODULE 14 ---
    story.append(Paragraph("Module 14: System Administration, Security & Audit Logs (apps/audit/)", styles['ModuleTitle']))
    m14_items = [
        ("Enterprise Settings Console (system_settings.html)",
         "Multi-tab configuration hub: General, User Management, Roles, Project Settings, Notifications, Security, Appearance, System, and Integrations.",
         "Provides IT administrators full sovereign control over company branding, domain configurations, and defaults."),
        ("Organization Branding & Logo Upload with Live Preview",
         "Customizes company name, support email, phone, physical headquarters address, and custom logo.",
         "Maintains strong corporate brand identity and delivers a professional white-labeled experience for employees and clients."),
        ("SMTP Email Server Configuration with Password Toggle",
         "Integrates internal corporate mail servers (Gmail, SendGrid, Amazon SES, Exchange) with host, port, and TLS switches.",
         "Ensures reliable transactional email delivery for invites, password resets, and critical deadline alerts."),
        ("One-Click Database Backup Creation & Instant Download (/audit/settings/backup/*)",
         "Automated endpoint that generates full SQL database dumps with timestamped filenames for immediate secure download.",
         "Guarantees business continuity, disaster recovery readiness, and data sovereignty compliance."),
        ("System Cache Purge & Database Optimization Utilities (/audit/settings/cache/* & db/*)",
         "Administrative tools to flush application cache and execute SQL table defragmentation and index optimization.",
         "Maintains blistering application response times even as data scales to millions of records without needing server restarts."),
        ("SOC2-Style Immutable Audit Logs (audit_logs.html)",
         "Cryptographically bound event registry recording every login, record creation, modification, deletion, timestamp, and IP address.",
         "Satisfies strict regulatory audits (SOC2 Type II, HIPAA, GDPR, ISO 27001) and provides indisputable forensic evidence in disputes.")
    ]
    for sub, desc, ben in m14_items:
        story.append(Paragraph(f"• <b>{sub}:</b> {desc}", styles['BulletCustom']))
        story.append(Paragraph(f"<i>Corporate Benefit:</i> {ben}", styles['BenefitText']))

    story.append(Spacer(1, 15))

    # ==========================================
    # ROI COMPARISON TABLE
    # ==========================================
    story.append(Paragraph("3. Executive ROI & Strategic Business Impact", styles['SectionHeader']))
    story.append(Paragraph(
        "A quantitative and operational comparison between running disconnected commercial SaaS tools versus deploying TaskWave:",
        styles['BodyCustom']
    ))
    story.append(Spacer(1, 4))

    table_data = [
        [
            Paragraph("<b>Operational Dimension</b>", styles['TableHeader']),
            Paragraph("<b>Fragmented Commercial Tools (Slack + Jira + Zoom + Drive)</b>", styles['TableHeader']),
            Paragraph("<b>TaskWave Unified Enterprise Suite</b>", styles['TableHeader'])
        ],
        [
            Paragraph("<b>Monthly Software Costs</b>", styles['TableCellBold']),
            Paragraph("$50 to $120 per user / month across 4+ separate subscriptions.", styles['TableCell']),
            Paragraph("<b>$0 per-seat fees.</b> Single self-hosted or private cloud instance.", styles['TableCell'])
        ],
        [
            Paragraph("<b>Employee Context Switching</b>", styles['TableCellBold']),
            Paragraph("High. 25–30% of workday lost toggling between apps and browser tabs.", styles['TableCell']),
            Paragraph("<b>Zero.</b> All tasks, chats, files, and video calls reside in one unified tab.", styles['TableCell'])
        ],
        [
            Paragraph("<b>Security & Compliance</b>", styles['TableCellBold']),
            Paragraph("Proprietary corporate discussions and files stored across 4 third-party clouds.", styles['TableCell']),
            Paragraph("<b>100% Owned Data Sovereignty.</b> Complete database encryption and audit logs.", styles['TableCell'])
        ],
        [
            Paragraph("<b>Offboarding & Access Revocation</b>", styles['TableCellBold']),
            Paragraph("Complex. IT must manually revoke credentials across 5 independent admin consoles.", styles['TableCell']),
            Paragraph("<b>Instant.</b> Disabling one TaskWave account terminates all chat, file, and task access.", styles['TableCell'])
        ],
        [
            Paragraph("<b>Management Visibility</b>", styles['TableCellBold']),
            Paragraph("Siloed. Progress in Jira does not reflect in timesheets or financial dashboards.", styles['TableCell']),
            Paragraph("<b>Unified BI.</b> Live correlation between tasks, overtime, members, and project progress.", styles['TableCell'])
        ]
    ]

    t_roi = Table(table_data, colWidths=[120, 192, 192])
    t_roi.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_BG])
    ]))
    story.append(t_roi)
    story.append(Spacer(1, 15))

    # ==========================================
    # CONCLUSION & SIGN-OFF
    # ==========================================
    story.append(Paragraph("4. Conclusion & Organizational Sign-Off", styles['SectionHeader']))
    story.append(Paragraph(
        "TaskWave transcends standard project management by providing a cohesive, enterprise-wide operating system. "
        "By systematically unifying execution (Tasks & Projects), communication (Messaging & Video Meetings), "
        "compliance (Overtime & Audit Logs), and intelligence (Analytics & Reports), TaskWave enables modern organizations "
        "to move faster, operate with total transparency, and maximize operational profitability while safeguarding intellectual property.",
        styles['BodyCustom']
    ))
    story.append(Spacer(1, 10))

    signoff_data = [
        [
            Paragraph("<b>Prepared For:</b> TaskWave Enterprise Stakeholders", styles['TableCell']),
            Paragraph("<b>Status:</b> Production Ready & Verified", styles['TableCell'])
        ],
        [
            Paragraph("<b>Release:</b> v1.0.0 Enterprise Edition", styles['TableCell']),
            Paragraph("<b>Repository:</b> https://github.com/laweeza786/MiniProjectTaskwave.git", styles['TableCell'])
        ]
    ]
    t_sign = Table(signoff_data, colWidths=[250, 254])
    t_sign.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), LIGHT_BG),
        ('BOX', (0,0), (-1,-1), 1, BORDER_COLOR),
        ('INNERGRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_sign)

    # Build Document using NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF report: {output_filename}")


if __name__ == "__main__":
    out_dir = r"c:\Users\MD NAWAZISH\Downloads\TaskWave"
    pdf_path = os.path.join(out_dir, "TaskWave_Comprehensive_Module_Report.pdf")
    build_pdf_report(pdf_path)

