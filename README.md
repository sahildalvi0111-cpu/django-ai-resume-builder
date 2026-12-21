# Django AI Resume Builder

A full-stack web application built with **Django**, **xhtml2pdf**, **Pillow**, and **Google Gemini AI** that lets users generate professional, ATS-friendly A4 PDF resumes in minutes.

## Key Features
- **6+ Professional A4 PDF Templates** rendered cleanly using `xhtml2pdf`
- **AI-Powered Summary Generation** integrated via the Gemini API
- **Profile Image Processing** with automatic circular cropping using `Pillow`
- **Security Hardening** with login rate-limiting (`django-axes`) and `.env` secret management (`python-dotenv`)

## Tech Stack
- **Backend:** Python, Django
- **PDF Engine:** `xhtml2pdf`
- **Image Processing:** Pillow
- **AI Integration:** Google Gemini API
- **Security:** `django-axes`, `python-dotenv`

## Local Setup
1. Clone the repository and install dependencies:
   ```bash
   pip install -r requirements.txt
