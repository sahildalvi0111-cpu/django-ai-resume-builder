# Resume Builder - Project Design

## 1. Project Overview

Resume Builder is a Django-based web application that allows users to create, view, and manage their resumes online. The application provides a simple interface for generating professional resumes with structured data input and formatted output.

## 2. Technology Stack

- **Framework**: Django (Python web framework)
- **Database**: SQLite3
- **Frontend**: HTML/CSS
- **Template Engine**: Django Template Language (DTL)
- **Server**: Django Development Server / WSGI

## 3. Project Architecture

### Directory Structure

```
resume_builder/
├── core/                    # Django project configuration
│   ├── settings.py         # Project settings and configurations
│   ├── urls.py             # URL routing configuration
│   ├── wsgi.py             # WSGI application
│   ├── asgi.py             # ASGI application
│   └── __init__.py
├── home/                    # Main application
│   ├── templates/          # HTML templates
│   │   ├── index.html      # Resume input form page
│   │   └── resume.html     # Resume output/display page
│   ├── views.py            # View controllers
│   ├── models.py           # Database models (to be implemented)
│   ├── admin.py            # Django admin configuration
│   ├── apps.py             # App configuration
│   ├── tests.py            # Unit tests
│   └── __init__.py
├── db.sqlite3              # SQLite database
├── manage.py               # Django management script
└── requirements.txt        # Python dependencies
```

## 4. Current Components

### 4.1 Views (`home/views.py`)

**home(request)**
- Route: `/`
- Method: GET
- Purpose: Display the main resume creation form
- Returns: Renders `index.html`

**gen_resume(request)**
- Route: `/resume/`
- Method: GET, POST
- Purpose: 
  - GET: Display the resume input form
  - POST: Accept form data and generate resume
- Returns: 
  - GET: Renders `index.html`
  - POST: Renders `resume.html` with form data

### 4.2 URL Routes (`core/urls.py`)

| Route | View | Name | Purpose |
|-------|------|------|---------|
| `/` | home | home | Display home page |
| `/resume/` | gen_resume | resume | Resume generation |
| `/admin/` | Django Admin | admin | Admin panel |

### 4.3 Templates

**index.html** - Resume Creation Form ✅ Enhanced
- Professional photo upload with preview ✅
- Personal information section (Name, Email, Phone)
- Address field ✅
- Professional Summary field
- Additional Summary field ✅
- **Education section** ✅ (Institution, Degree, Field of Study, Graduation Year)
- Responsive form layout
- File upload support with `multipart/form-data`
- JavaScript photo preview functionality ✅
- Form submission to `/resume/` endpoint

**resume.html** - Resume Display Page ✅ Enhanced
- Professional circular photo display ✅
- Header with name and contact information
- Address with location icon ✅
- Professional Summary section
- **Education section** ✅ (displays education details with styling)
- Print/PDF download functionality
- "Create Another" button to restart
- Print-optimized CSS

## 5. URL Flow Diagram

```
User
  ↓
GET / → home view → index.html (form)
  ↓
POST /resume/ → gen_resume view → resume.html (output)
```

## 6. Database Schema (Implemented)

The application now includes database models for storing resume data:

### Resume Model ✅
- `id` (Primary Key)
- `user` (Foreign Key to User - optional)
- `name` (CharField)
- `email` (EmailField)
- `phone` (CharField)
- `address` (CharField) ✅ - City, State, Country
- `about` (TextField - optional)
- `photo` (ImageField) ✅ - Professional photo/avatar
- `summary` (TextField - optional) ✅ - Additional summary information
- `created_at` (DateTimeField)
- `updated_at` (DateTimeField)

### Education Model ✅
- `id` (Primary Key)
- `resume` (Foreign Key to Resume)
- `institution` (CharField) - University or Educational Institution
- `degree` (CharField) - Bachelor's, Master's, etc.
- `field` (CharField) - Field of Study or Major
- `graduation_year` (IntegerField)
- `created_at` (DateTimeField)

### Experience Model (Planned)
- `id` (Primary Key)
- `resume` (Foreign Key to Resume)
- `job_title` (CharField)
- `company` (CharField)
- `duration` (CharField)
- `description` (TextField)
- `created_at` (DateTimeField)

### Skill Model (Planned)
- `id` (Primary Key)
- `resume` (Foreign Key to Resume)
- `skill_name` (CharField)
- `proficiency` (CharField) - Beginner, Intermediate, Advanced, Expert

## 7. Data Flow

```
User Input (index.html form)
    ↓
Form Submission (POST /resume/)
    ↓
View Processing (gen_resume)
    ↓
Template Rendering (resume.html)
    ↓
Resume Output Display
```

## 8. Current Limitations

1. No persistent data storage - resume data is not saved to database
2. No user authentication system
3. Form data is not validated on server-side
4. No file export functionality (PDF, DOCX)
5. Single-session data handling only

## 9. Future Enhancements

1. **User Authentication**: Add login/registration system
2. **Data Persistence**: Implement models to save resumes to database
3. **Resume Templates**: Multiple resume design templates
4. **Export Functionality**: PDF/DOCX/TXT export options
5. **Edit & Update**: Ability to modify saved resumes
6. **Print Support**: Optimized print stylesheet
7. **Form Validation**: Client-side and server-side validation
8. **API Development**: RESTful API for mobile app support

## 10. Installation & Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

## 11. Using Media Files (Photo Upload)

The application now supports photo uploads:

1. **Media Directory**: Photos are stored in `media/resume_photos/`
2. **Configuration**: Already configured in `settings.py`
3. **Upload**: Users can upload photos through the form with preview
4. **Display**: Photos appear as circular avatars on the resume

To serve media files in development, ensure your Django development server is running. For production, configure a web server (Nginx, Apache) or cloud storage service (S3, etc.).

## 12. Development Notes

- **Secret Key**: Currently insecure (marked as 'django-insecure-key') - should be changed in production
- **Debug Mode**: Enabled for development - must be disabled in production
- **ALLOWED_HOSTS**: Empty - should be configured for production
- **Static Files**: Need configuration for production deployment
- **Media Files**: Configure proper storage backend (S3, etc.) for production
