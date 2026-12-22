import json
import random
import re
from PIL import Image, ImageDraw
import os
from google import genai
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import get_template
from django.views.decorators.http import require_POST
from xhtml2pdf import pisa

from .forms import ProfileForm, RegisterForm, ResumeForm
from .models import Education, Experience, Profile, Project, Resume, Skill


def _parse_year(val):
    if not val:
        return None
    val = str(val).strip()
    return int(val) if val.isdigit() else None


def _save_related_items(request, resume):
    # Skills
    skills_data = request.POST.get("skills", "")
    if skills_data:
        for skill in skills_data.split(","):
            clean_skill = skill.strip()
            if clean_skill:
                Skill.objects.create(resume=resume, name=clean_skill)

    # Experiences
    companies = request.POST.getlist("company[]")
    roles = request.POST.getlist("role[]")
    start_years = request.POST.getlist("start_year[]")
    end_years = request.POST.getlist("end_year[]")
    descriptions = request.POST.getlist("description[]")

    for i in range(len(companies)):
        company = companies[i].strip() if i < len(companies) else ""
        role = roles[i].strip() if i < len(roles) else ""
        if company or role:
            Experience.objects.create(
                resume=resume,
                company=company,
                role=role,
                start_year=_parse_year(
                    start_years[i] if i < len(start_years) else None
                ),
                end_year=_parse_year(end_years[i] if i < len(end_years) else None),
                description=descriptions[i].strip() if i < len(descriptions) else "",
            )

    # Projects
    titles = request.POST.getlist("project_title[]")
    tech_stacks = request.POST.getlist("project_tech[]")
    live_links = request.POST.getlist("project_link[]")
    descs = request.POST.getlist("project_description[]")

    for i in range(len(titles)):
        title = titles[i].strip() if i < len(titles) else ""
        if title:
            Project.objects.create(
                resume=resume,
                title=title,
                tech_stack=tech_stacks[i].strip() if i < len(tech_stacks) else "",
                live_link=live_links[i].strip() if i < len(live_links) else "",
                description=descs[i].strip() if i < len(descs) else "",
            )

    # Education
    degrees = request.POST.getlist("degree[]")
    colleges = request.POST.getlist("college[]")
    fields = request.POST.getlist("field[]")
    years = request.POST.getlist("year[]")

    for i in range(len(degrees)):
        degree = degrees[i].strip() if i < len(degrees) else ""
        college = colleges[i].strip() if i < len(colleges) else ""
        if degree or college:
            Education.objects.create(
                resume=resume,
                degree=degree,
                institution=college,
                field=fields[i].strip() if i < len(fields) else "",
                graduation_year=_parse_year(years[i] if i < len(years) else None),
            )


def generate_summary(name, skills, job_title):
    api_key = getattr(settings, "GEMINI_API_KEY", "")
    print("=== GEMINI DEBUG: Key present? ===", bool(api_key), "Length:", len(api_key))

    if not api_key or api_key == "TUZHI_REAL_AIzaSy_KEY_ITHE_TAK":
        return "ERROR: GEMINI_API_KEY settings.py madhye set nahiye!"

    try:
        client = genai.Client(api_key=api_key)
        prompt = (
            f"Write a crisp, ATS-friendly 3-line professional resume summary "
            f"for {name}, applying for the role of {job_title}. "
            f"Key skills: {skills}. "
            f"Return only the plain paragraph, no quotes or markdown."
        )
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )
        print("=== GEMINI SUCCESS ===")
        return response.text.strip()
    except Exception as e:
        print("=== GEMINI ERROR ===", e)
        return f"GEMINI ERROR: {e}"


@login_required
@transaction.atomic
def create_resume(request):
    selected_template = request.GET.get("template", "modern")
    valid_templates = [choice[0] for choice in Resume.TEMPLATE_CHOICES]
    if selected_template not in valid_templates:
        selected_template = "modern"

    if request.method == "POST":
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            skills_data = request.POST.get("skills", "")
            if not resume.summary.strip():
                resume.summary = generate_summary(
                    resume.name, skills_data, resume.job_title
                )
            resume.save()
            _save_related_items(request, resume)
            messages.success(request, "Resume created successfully!")
            return redirect("resume", id=resume.id)
    else:
        # HA LINE MAHATVACHA: dropdown madhye default selected template set karto!
        form = ResumeForm(initial={"template": selected_template})

    return render(
        request,
        "create_resume.html",
        {
            "form": form,
            "selected_template": selected_template,
        },
    )


@login_required
@transaction.atomic
def edit_resume(request, id):
    resume = get_object_or_404(Resume, id=id, user=request.user)

    if request.method == "POST":
        form = ResumeForm(request.POST, request.FILES, instance=resume)
        if form.is_valid():
            updated_resume = form.save(commit=False)
            if not updated_resume.summary.strip():
                updated_resume.summary = generate_summary(
                    updated_resume.name,
                    request.POST.get("skills", ""),
                    updated_resume.job_title,
                )
            updated_resume.save()

            resume.skills.all().delete()
            resume.experiences.all().delete()
            resume.projects.all().delete()
            resume.educations.all().delete()

            _save_related_items(request, updated_resume)
            messages.success(request, "Resume updated successfully!")
            return redirect("resume", id=updated_resume.id)
    else:
        form = ResumeForm(instance=resume)

    existing_skills = ", ".join(resume.skills.values_list("name", flat=True))
    return render(
        request,
        "create_resume.html",
        {
            "form": form,
            "resume": resume,
            "existing_skills": existing_skills,
        },
    )


@login_required
def duplicate_resume(request, id):
    original = get_object_or_404(Resume, id=id, user=request.user)
    clone = Resume.objects.create(
        user=request.user,
        name=f"{original.name} (Copy)",
        job_title=original.job_title,
        email=original.email,
        phone=original.phone,
        address=original.address,
        linkedin_url=original.linkedin_url,
        github_url=original.github_url,
        summary=original.summary,
        languages=original.languages,
        photo=original.photo,
        template=original.template,
        accent_color=original.accent_color,
    )
    for s in original.skills.all():
        Skill.objects.create(resume=clone, name=s.name)
    for e in original.experiences.all():
        Experience.objects.create(
            resume=clone,
            role=e.role,
            company=e.company,
            start_year=e.start_year,
            end_year=e.end_year,
            description=e.description,
        )
    for p in original.projects.all():
        Project.objects.create(
            resume=clone,
            title=p.title,
            tech_stack=p.tech_stack,
            live_link=p.live_link,
            description=p.description,
        )
    for ed in original.educations.all():
        Education.objects.create(
            resume=clone,
            institution=ed.institution,
            degree=ed.degree,
            field=ed.field,
            graduation_year=ed.graduation_year,
        )
    messages.success(request, "Resume duplicated!")
    return redirect("dashboard")


@login_required
def gen_resume(request, id):
    resume = get_object_or_404(Resume, id=id, user=request.user)
    template_map = {
        "modern": "modern_resume.html",
        "amber_grid": "templates_resumes/amber_grid.html",
        "editorial_circle": "templates_resumes/editorial_circle.html",
        "ats_classic": "templates_resumes/ats_classic.html",
        "cyan_sidebar": "templates_resumes/cyan_sidebar.html",
        "emerald_wave": "templates_resumes/emerald_wave.html",
        "charcoal_banner": "templates_resumes/charcoal_banner.html",
        "classic": "classic_resume.html",
        "minimal": "minimal_resume.html",
    }
    template_name = template_map.get(resume.template, "modern_resume.html")
    return render(request, template_name, {"resume": resume})


@login_required
def preview_resume(request, id):
    resume = get_object_or_404(Resume, id=id, user=request.user)
    context = {
        "resume": resume,
        "skills": resume.skills.all(),
        "experiences": resume.experiences.all(),
        "projects": resume.projects.all(),
        "educations": resume.educations.all(),
    }
    return render(request, "modern_resume.html", context)


@login_required
def download_resume(request, id):
    resume = get_object_or_404(Resume, id=id, user=request.user)
    pdf_template_map = {
        "modern": "templates_resumes/pdf_modern_navy.html",
        "amber_grid": "templates_resumes/pdf_amber_grid.html",
        "editorial_circle": "templates_resumes/pdf_editorial_circle.html",
        "ats_classic": "templates_resumes/pdf_ats_classic.html",
        "cyan_sidebar": "templates_resumes/pdf_cyan_sidebar.html",
        "emerald_wave": "templates_resumes/pdf_emerald_wave.html",
        "charcoal_banner": "templates_resumes/pdf_charcoal_banner.html",
    }
    pdf_template = pdf_template_map.get(resume.template, "pdf_resume.html")

    # Circle photo logic
    photo_path = resume.photo.path if resume.photo else None
    if resume.photo and resume.template in [
        "editorial_circle",
        "modern",
        "modern_navy",
    ]:
        photo_path = make_circle_photo(resume.photo.path)

    print("TEMPLATE NAME:", resume.template)
    print("PHOTO PATH:", photo_path)

    context = {
        "resume": resume,
        "skills": resume.skills.all(),
        "experiences": resume.experiences.all(),
        "projects": resume.projects.all(),
        "educations": resume.educations.all(),
        "photo_path": photo_path,
        "accent": resume.accent_color or "#2563eb",
    }
    template = get_template(pdf_template)
    html = template.render(context)

    response = HttpResponse(content_type="application/pdf")
    safe_name = resume.slug or f"resume-{resume.id}"
    response["Content-Disposition"] = f'attachment; filename="{safe_name}.pdf"'

    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse("Error generating PDF", status=500)
    return response


@login_required
def dashboard(request):
    resumes = Resume.objects.filter(user=request.user).order_by("-updated_at", "-id")
    return render(request, "dashboard.html", {"resumes": resumes})


@login_required
def delete_resume(request, id):
    resume = get_object_or_404(Resume, id=id, user=request.user)
    resume.delete()
    messages.success(request, "Resume deleted.")
    return redirect("dashboard")


def register(request):
    next_url = request.GET.get("next") or request.POST.get("next")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user, defaults={"name": user.username})
            login(request, user)
            if next_url:
                return redirect(next_url)
            return redirect("select_template")
    else:
        form = RegisterForm()
    return render(request, "register.html", {"form": form, "next": next_url})


def public_resume(request, slug):
    resume = get_object_or_404(Resume, slug=slug)
    Resume.objects.filter(pk=resume.pk).update(views_count=F("views_count") + 1)
    resume.refresh_from_db()
    return render(request, "resume.html", {"resume": resume})


@login_required
def profile(request):
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile_obj)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated!")
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile_obj)
    return render(request, "profile.html", {"profile": profile_obj, "form": form})


def select_template(request):
    templates_list = [
        {
            "id": "modern",  # 9
            "name": "Modern",
            "desc": "Clean two-column layout",
            "badge": "Popular",
            "img": "images/templates/Mordern_navy.png",
        },
        {
            "id": "amber_grid",  # 1
            "name": "Amber Grid",
            "desc": "Bold grid with warm accents",
            "badge": "Creative",
            "img": "images/templates/amber executive.png",
        },
        {
            "id": "editorial_circle",  # 6
            "name": "Editorial Circle",
            "desc": "Elegant editorial style",
            "badge": "Design",
            "img": "images/templates/editorial circle.png",
        },
        {
            "id": "ats_classic",  # 2
            "name": "ATS Classic",
            "desc": "Simple ATS-friendly format",
            "badge": "ATS Best",
            "img": "images/templates/ATS Coreparate Clean.png",
        },
        {
            "id": "cyan_sidebar",  # 5
            "name": "Cyan Sidebar",
            "desc": "Sharp sidebar profile layout",
            "badge": "Tech",
            "img": "images/templates/Cyan IT Sidebar.png",
        },
        {
            "id": "emerald_wave",  # 7
            "name": "Emerald Wave",
            "desc": "Fresh modern header wave",
            "badge": "Modern",
            "img": "images/templates/Emrald Fresh.png",
        },
        {
            "id": "charcoal_banner",  # 3
            "name": "Charcoal Banner",
            "desc": "Executive dark top banner",
            "badge": "Executive",
            "img": "images/templates/Charcoal Excutive.png",
        },
        {
            "id": "minimal",
            "name": "Minimal",
            "desc": "Distraction-free clean look",
            "badge": "Clean",
            "img": "images/templates/minimal.png",
        },
    ]
    return render(request, "select_template.html", {"templates": templates_list})


@require_POST
def generate_ai_summary(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    name = data.get("name", "Candidate")
    skills = data.get("skills", "")
    job_title = data.get("job_title", "Software Developer")
    summary = generate_summary(name, skills, job_title)
    return JsonResponse({"summary": summary})


@login_required
@require_POST
def calculate_ats_score(request, id):
    resume = get_object_or_404(Resume, id=id, user=request.user)
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    job_desc = data.get("job_description", "").lower()
    if not job_desc.strip():
        return JsonResponse(
            {"error": "Please paste a job description first."}, status=400
        )

    stopwords = {
        "and",
        "the",
        "for",
        "with",
        "you",
        "are",
        "will",
        "have",
        "from",
        "that",
        "this",
        "our",
        "your",
        "work",
        "team",
        "years",
        "experience",
        "skills",
        "ability",
        "strong",
        "knowledge",
        "using",
        "role",
        "job",
        "required",
    }
    jd_words = {
        w for w in re.findall(r"[a-zA-Z0-9+#.]{3,}", job_desc) if w not in stopwords
    }

    resume_blob = " ".join(
        [
            resume.job_title or "",
            resume.summary or "",
            " ".join(resume.skills.values_list("name", flat=True)),
            " ".join(f"{e.role} {e.description}" for e in resume.experiences.all()),
            " ".join(
                f"{p.title} {p.tech_stack} {p.description}"
                for p in resume.projects.all()
            ),
        ]
    ).lower()

    matched = sorted([w for w in jd_words if w in resume_blob])
    missing = sorted([w for w in jd_words if w not in resume_blob])[:12]

    score = int((len(matched) / max(len(jd_words), 1)) * 100)
    score = min(max(score, 15), 98)

    return JsonResponse(
        {
            "score": score,
            "matched_count": len(matched),
            "total_keywords": len(jd_words),
            "matched_keywords": matched[:15],
            "missing_keywords": missing,
        }
    )


def make_circle_photo(image_path):
    """Photo la circle madhye crop karun PNG return karto."""
    if not image_path or not os.path.exists(image_path):
        return image_path

    img = Image.open(image_path).convert("RGBA")
    size = min(img.size)

    # Center square crop
    left = (img.width - size) // 2
    top = (img.height - size) // 2
    img = img.crop((left, top, left + size, top + size))
    img = img.resize((300, 300), Image.LANCZOS)

    # Circle mask
    mask = Image.new("L", (300, 300), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, 299, 299), fill=255)

    # Transparent background + circle photo
    output = Image.new("RGBA", (300, 300), (255, 255, 255, 0))
    output.paste(img, (0, 0), mask)

    # Black circle border
    border_draw = ImageDraw.Draw(output)
    border_draw.ellipse((2, 2, 297, 297), outline=(17, 24, 39, 255), width=6)

    circle_path = image_path.rsplit(".", 1)[0] + "_circle.png"
    output.save(circle_path, "PNG")
    return circle_path
