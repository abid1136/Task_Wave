"""
TaskWave - Seed Data Management Command
Populates the database with core configuration and the 5 organization members:
- System Settings
- Roles & Permissions
- Departments (Engineering, UI/UX Design, Product Management, Quality Assurance, Marketing & Sales)
- 5 Members: Md Abid, Junaid, Maaz Saqlain, Ibrar Ansari, Abu Hasan
- Task Categories
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from apps.users.models import User, Role, Permission
from apps.departments.models import Department
from apps.projects.models import Project, ProjectMember
from apps.tasks.models import Task, TaskCategory, TaskAssignee
from apps.audit.models import SystemSettings


class Command(BaseCommand):
    help = 'Seeds database with core roles, departments, and the 5 TaskWave members'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE('Starting TaskWave database setup...'))

        # 1. System Settings
        SystemSettings.objects.get_or_create(
            pk=1,
            defaults={
                'org_name': 'TaskWave Solutions Inc.',
                'org_email': 'contact@taskwave.io',
                'org_phone': '+1 (555) 928-3928',
                'primary_color': '#0D9488',
                'theme': 'light',
            },
        )

        # 2. Permissions & Roles
        perm_data = [
            ('view_dashboard', 'View Dashboard', 'Dashboard'),
            ('manage_projects', 'Manage Projects', 'Projects'),
            ('manage_tasks', 'Manage Tasks', 'Tasks'),
            ('manage_kanban', 'Manage Kanban Board', 'Kanban'),
            ('manage_calendar', 'Manage Calendar Events', 'Calendar'),
            ('view_members', 'View Team Members', 'Members'),
            ('manage_departments', 'Manage Departments', 'Departments'),
            ('send_messages', 'Send Messages & Chat', 'Messaging'),
            ('view_notifications', 'View Notifications', 'Notifications'),
            ('view_analytics', 'View Analytics & Metrics', 'Analytics'),
            ('manage_overtime', 'Manage Overtime Requests', 'Overtime'),
            ('generate_reports', 'Generate Reports & Exports', 'Reports'),
            ('manage_files', 'Manage File Repository', 'Files'),
            ('manage_meetings', 'Manage Meetings & Video', 'Meetings'),
            ('manage_users', 'Manage User Accounts', 'Administration'),
            ('manage_roles', 'Manage Roles & Permissions', 'Administration'),
            ('view_audit_logs', 'View Audit & Activity Logs', 'Administration'),
            ('manage_settings', 'Manage System Settings', 'Administration'),
        ]

        permissions = {}
        for codename, name, module in perm_data:
            p, _ = Permission.objects.get_or_create(
                codename=codename,
                defaults={'name': name, 'module': module},
            )
            permissions[codename] = p

        role_configs = {
            'Administrator': list(permissions.values()),
            'Project Manager': [
                permissions['view_dashboard'], permissions['manage_projects'], permissions['manage_tasks'],
                permissions['manage_kanban'], permissions['manage_calendar'], permissions['view_members'],
                permissions['manage_departments'], permissions['send_messages'], permissions['view_notifications'],
                permissions['view_analytics'], permissions['manage_overtime'], permissions['generate_reports'],
                permissions['manage_files'], permissions['manage_meetings'],
            ],
            'Team Lead': [
                permissions['view_dashboard'], permissions['manage_tasks'], permissions['manage_kanban'],
                permissions['manage_calendar'], permissions['view_members'], permissions['send_messages'],
                permissions['view_notifications'], permissions['view_analytics'], permissions['manage_overtime'],
                permissions['manage_files'], permissions['manage_meetings'],
            ],
            'Employee': [
                permissions['view_dashboard'], permissions['manage_tasks'], permissions['manage_kanban'],
                permissions['manage_calendar'], permissions['view_members'], permissions['send_messages'],
                permissions['view_notifications'], permissions['manage_overtime'], permissions['manage_files'],
                permissions['manage_meetings'],
            ],
            'Viewer': [
                permissions['view_dashboard'], permissions['view_members'], permissions['view_notifications'],
            ],
        }

        roles = {}
        for role_name, perms in role_configs.items():
            r, _ = Role.objects.get_or_create(
                name=role_name,
                defaults={'description': f'Default {role_name} role with assigned permissions.'},
            )
            r.permissions.set(perms)
            roles[role_name] = r

        # 3. Departments
        departments_data = [
            ('Engineering', 'Software development, infrastructure, and technical operations.', 'bi-laptop', 'eng@taskwave.io'),
            ('UI/UX Design', 'Product design, user research, wireframing, and visual assets.', 'bi-palette', 'design@taskwave.io'),
            ('Product Management', 'Product vision, sprint backlogs, and stakeholder requirements.', 'bi-kanban', 'product@taskwave.io'),
            ('Quality Assurance', 'Automated and manual testing, compliance, and bug tracking.', 'bi-check2-circle', 'qa@taskwave.io'),
            ('Marketing & Sales', 'Brand management, growth analytics, and outreach.', 'bi-megaphone', 'marketing@taskwave.io'),
        ]

        departments = {}
        for name, desc, icon, email in departments_data:
            dept, _ = Department.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'icon': icon, 'email': email, 'status': 'active'},
            )
            departments[name] = dept

        # 4. Members (5 total)
        default_pwd = 'TaskWave2026!'
        users_seed = [
            ('admin@taskwave.io', 'Md', 'Abid', 'Administrator', 'Engineering', 'EMP-001', ''),
            ('junaid@taskwave.io', 'Junaid', '', 'Employee', 'Product Management', 'EMP-002', ''),
            ('maaz.saqlain@taskwave.io', 'Maaz', 'Saqlain', 'Employee', 'Engineering', 'EMP-003', ''),
            ('ibrar.ansari@taskwave.io', 'Ibrar', 'Ansari', 'Employee', 'UI/UX Design', 'EMP-004', ''),
            ('abu.hasan@taskwave.io', 'Abu', 'Hasan', 'Employee', 'Quality Assurance', 'EMP-005', ''),
        ]

        users = {}
        for email, first, last, role_name, dept_name, emp_id, skills in users_seed:
            user = User.objects.filter(email=email).first()
            if not user:
                user = User.objects.create(
                    email=email,
                    first_name=first,
                    last_name=last,
                    role=roles[role_name],
                    department=departments[dept_name],
                    employee_id=emp_id,
                    skills=skills,
                    account_status='active',
                    is_active=True,
                    is_staff=(role_name == 'Administrator'),
                    is_superuser=(role_name == 'Administrator'),
                    joined_date=timezone.now().date(),
                )
                user.set_password(default_pwd)
                user.save()
            users[email] = user

        departments['Engineering'].head = users['admin@taskwave.io']
        departments['Engineering'].save()

        # 5. Task Categories
        cat_data = [
            ('Frontend Development', '#3b82f6', 'bi-window-stack'),
            ('Backend API', '#10b981', 'bi-server'),
            ('UI/UX Design', '#8b5cf6', 'bi-palette'),
            ('Bug Fix', '#ef4444', 'bi-bug'),
            ('DevOps & Infrastructure', '#f59e0b', 'bi-cloud'),
            ('QA & Testing', '#06b6d4', 'bi-shield-check'),
        ]
        for cname, color, icon in cat_data:
            TaskCategory.objects.get_or_create(
                name=cname,
                defaults={'color': color, 'icon': icon},
            )

        # 6. Core Project & Tasks (4 tasks per employee + 4 future Kanban tasks)
        today = timezone.now().date()
        admin_user = users['admin@taskwave.io']
        project, _ = Project.objects.get_or_create(
            name='TaskWave Platform',
            defaults={
                'description': 'Core TaskWave enterprise workspace & collaboration platform.',
                'department': departments['Engineering'],
                'project_key': 'TW-CORE',
                'priority': 'high',
                'status': 'active',
                'manager': admin_user,
                'created_by': admin_user,
                'start_date': today - timedelta(days=15),
                'end_date': today + timedelta(days=45),
            },
        )
        ProjectMember.objects.get_or_create(project=project, user=admin_user, defaults={'role': 'manager'})
        for email, u in users.items():
            if email != 'admin@taskwave.io':
                ProjectMember.objects.get_or_create(project=project, user=u, defaults={'role': 'member'})

        if Task.objects.count() == 0:
            tasks_per_employee = {
                'junaid@taskwave.io': [
                    ('Finalize Q1 Sprint Roadmap', 'Define sprint milestones and deliverable targets.', 'completed', 'high', -3),
                    ('Coordinate Team Resource Plan', 'Align weekly capacity across engineering and QA.', 'submitted', 'medium', 2),
                    ('Prepare Client Progress Deck', 'Compile milestone status and velocity metrics.', 'in_progress', 'high', 7),
                    ('Future: Q1 Retrospective & Planning', 'Schedule and prepare agenda for next quarter.', 'assigned', 'medium', 21),
                ],
                'maaz.saqlain@taskwave.io': [
                    ('Optimize Database Query Indexes', 'Add composite indexes for task and project lookups.', 'completed', 'high', -2),
                    ('Implement API Rate Limiting', 'Protect authentication and REST endpoints.', 'submitted', 'high', 3),
                    ('Build Real-Time Notification Hook', 'Trigger instant alerts on task status transitions.', 'in_progress', 'medium', 9),
                    ('Future: Automated Backup Verification', 'Add scheduled integrity check for SQL backups.', 'assigned', 'high', 18),
                ],
                'ibrar.ansari@taskwave.io': [
                    ('Apply Ocean Teal Theme Tokens', 'Update primary brand colors across UI components.', 'completed', 'medium', -1),
                    ('Refine Kanban Card Spacing', 'Polish responsive layout for mobile and tablet.', 'submitted', 'medium', 4),
                    ('Design Empty State Illustrations', 'Create clean empty-state graphics for modules.', 'in_progress', 'low', 10),
                    ('Future: Dark Mode Contrast Audit', 'Verify WCAG AA contrast ratios for dark theme.', 'assigned', 'medium', 24),
                ],
                'abu.hasan@taskwave.io': [
                    ('Run Auth Security Regression Suite', 'Verify open-redirect and SSO production guards.', 'completed', 'urgent', -1),
                    ('Verify CSV Export Formatting', 'Validate task and overtime report CSV outputs.', 'submitted', 'medium', 3),
                    ('Test Role-Based Access Boundaries', 'Verify Employee permissions across all views.', 'in_progress', 'high', 8),
                    ('Future: Load Testing Before Launch', 'Simulate concurrent users on ASGI/Daphne.', 'assigned', 'high', 19),
                ],
            }

            for email, task_list in tasks_per_employee.items():
                emp = users[email]
                for title, desc, status, prio, offset_days in task_list:
                    t = Task.objects.create(
                        title=title,
                        description=desc,
                        project=project,
                        created_by=admin_user,
                        status=status,
                        priority=prio,
                        due_date=today + timedelta(days=offset_days),
                    )
                    TaskAssignee.objects.create(task=t, user=emp)

            future_kanban_tasks = [
                ('Future: Mobile Push Notifications', 'Integrate FCM/APNs alerts for task assignments.', 'low', 28),
                ('Future: Two-Factor Authentication (2FA)', 'Add TOTP authenticator support for all accounts.', 'high', 30),
                ('Future: Webhook Integrations Hub', 'Allow outgoing webhooks for external CI/CD tools.', 'medium', 35),
                ('Future: Annual Compliance Archive', 'Automate yearly audit log archival export.', 'low', 40),
            ]
            for title, desc, prio, offset_days in future_kanban_tasks:
                Task.objects.create(
                    title=title,
                    description=desc,
                    project=project,
                    created_by=admin_user,
                    status='assigned',
                    priority=prio,
                    due_date=today + timedelta(days=offset_days),
                )

        self.stdout.write(self.style.SUCCESS('\n============================================================'))
        self.stdout.write(self.style.SUCCESS(' TaskWave Database Successfully Initialized (5 Members)!'))
        self.stdout.write(self.style.SUCCESS('============================================================'))
        for email, first, last, role_name, *_ in users_seed:
            full_name = f'{first} {last}'.strip()
            self.stdout.write(f'  {full_name:<15} ({role_name:<15}): {email}')
        self.stdout.write(self.style.SUCCESS('============================================================\n'))
