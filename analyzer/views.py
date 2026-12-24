from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.utils import simpleSplit

from .forms import ResumeUploadForm
from .models import ResumeUpload
from .utils import extract_text_from_pdf, extract_skills
from .auth_forms import SignUpForm


def home(request):
    return render(request, 'analyzer/home.html')


def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = SignUpForm()

    return render(request, 'analyzer/signup.html', {'form': form})


@login_required
def upload_resume(request):
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)

        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()

            extracted_text = extract_text_from_pdf(resume.resume_file.path)
            found_skills, missing_skills, score = extract_skills(
                extracted_text,
                resume.target_role
            )

            resume.extracted_text = extracted_text
            resume.skills_found = ", ".join(found_skills)
            resume.missing_skills = ", ".join(missing_skills)
            resume.score = score
            resume.save()

            return redirect('result', resume_id=resume.id)
    else:
        form = ResumeUploadForm()

    return render(request, 'analyzer/upload_resume.html', {'form': form})


@login_required
def result(request, resume_id):
    resume = get_object_or_404(ResumeUpload, id=resume_id, user=request.user)

    suggestions = []

    if resume.score < 40:
        suggestions.append("Add more relevant skills to your resume.")
        suggestions.append("Include projects related to your target role.")
        suggestions.append("Mention tools and technologies clearly.")
    elif resume.score < 70:
        suggestions.append("Your resume is good, but it can be improved.")
        suggestions.append("Try to add the missing skills in projects or experience.")
    else:
        suggestions.append("Great! Your resume is strong.")
        suggestions.append("Keep your resume updated with recent projects and skills.")

    skills_found_list = []
    missing_skills_list = []

    if resume.skills_found:
        skills_found_list = resume.skills_found.split(", ")

    if resume.missing_skills:
        missing_skills_list = resume.missing_skills.split(", ")

    return render(request, 'analyzer/result.html', {
        'resume': resume,
        'suggestions': suggestions,
        'skills_found_list': skills_found_list,
        'missing_skills_list': missing_skills_list,
    })


@login_required
def history_view(request):
    resumes = ResumeUpload.objects.filter(user=request.user).order_by('-id')
    return render(request, 'analyzer/history.html', {'resumes': resumes})


@login_required
def delete_resume(request, resume_id):
    resume = get_object_or_404(ResumeUpload, id=resume_id, user=request.user)

    if request.method == 'POST':
        resume.delete()
        return redirect('history')

    return render(request, 'analyzer/delete_confirm.html', {'resume': resume})


@login_required
def download_pdf_report(request, resume_id):
    resume = get_object_or_404(ResumeUpload, id=resume_id, user=request.user)

    suggestions = []
    if resume.score < 40:
        suggestions.append("Add more relevant skills to your resume.")
        suggestions.append("Include projects related to your target role.")
        suggestions.append("Mention tools and technologies clearly.")
    elif resume.score < 70:
        suggestions.append("Your resume is good, but it can be improved.")
        suggestions.append("Try to add the missing skills in projects or experience.")
    else:
        suggestions.append("Great! Your resume is strong.")
        suggestions.append("Keep your resume updated with recent projects and skills.")

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="resume_report_{resume.id}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    y = height - 50

    def draw_heading(text):
        nonlocal y
        p.setFillColor(colors.darkblue)
        p.setFont("Helvetica-Bold", 14)
        p.drawString(40, y, text)
        y -= 20
        p.setStrokeColor(colors.grey)
        p.line(40, y, width - 40, y)
        y -= 20

    def draw_text_block(lines, font_name="Helvetica", font_size=11, indent=50, line_gap=15):
        nonlocal y
        p.setFillColor(colors.black)
        p.setFont(font_name, font_size)

        for line in lines:
            if y < 60:
                p.showPage()
                y = height - 50
                p.setFont(font_name, font_size)
            p.drawString(indent, y, line)
            y -= line_gap

    # Header box
    p.setFillColor(colors.HexColor("#0d6efd"))
    p.rect(0, height - 80, width, 80, fill=1, stroke=0)

    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 22)
    p.drawString(40, height - 45, "AI Resume Analyzer Report")

    y = height - 110

    # Candidate details
    draw_heading("Candidate Details")
    details = [
        f"Name: {resume.name}",
        f"Email: {resume.email}",
        f"Target Role: {resume.target_role}",
        f"Resume Score: {resume.score}%"
    ]
    draw_text_block(details)

    # Skills found
    draw_heading("Skills Found")
    skills_found_text = resume.skills_found if resume.skills_found else "No skills found"
    skills_found_lines = simpleSplit(skills_found_text, "Helvetica", 11, 480)
    draw_text_block([f"- {line}" for line in skills_found_lines])

    # Missing skills
    draw_heading("Missing Skills")
    missing_skills_text = resume.missing_skills if resume.missing_skills else "No missing skills"
    missing_skills_lines = simpleSplit(missing_skills_text, "Helvetica", 11, 480)
    draw_text_block([f"- {line}" for line in missing_skills_lines])

    # Suggestions
    draw_heading("Suggestions")
    suggestion_lines = []
    for suggestion in suggestions:
        wrapped = simpleSplit(suggestion, "Helvetica", 11, 480)
        for line in wrapped:
            suggestion_lines.append(f"- {line}")
    draw_text_block(suggestion_lines)

    # Extracted text
    draw_heading("Extracted Resume Text")
    extracted_text = resume.extracted_text if resume.extracted_text else "No extracted text available"
    text_lines = simpleSplit(extracted_text, "Helvetica", 10, 500)
    draw_text_block(text_lines, font_name="Helvetica", font_size=10, indent=40, line_gap=13)

    # Footer
    if y < 40:
        p.showPage()
        y = height - 50

    p.setStrokeColor(colors.lightgrey)
    p.line(40, 30, width - 40, 30)
    p.setFont("Helvetica-Oblique", 9)
    p.setFillColor(colors.grey)
    p.drawString(40, 18, "Generated by AI Resume Analyzer using Django")

    p.save()
    return response