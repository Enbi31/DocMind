import csv
import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

WEIGHTS = {
    "ai_programs": 0.25,
    "digital_infra": 0.20,
    "industry_partners": 0.20,
    "research_innovation": 0.20,
    "scale_readiness": 0.15
}

UNIVERSITIES = [
    ("VIT (Vellore Institute of Technology)", "https://vit.ac.in", 9.5, 9.0, 9.0, 9.0, 9.5, "Large engineering intake, dedicated AI/DS programs, VIT-TBI incubator, strong industry labs."),
    ("BITS Pilani", "https://www.bits-pilani.ac.in", 9.0, 9.0, 9.0, 9.5, 8.5, "APPCAIR (Centre for AI Research), strong tech culture, multi-campus private university."),
    ("SRM Institute of Science and Technology", "https://www.srmist.edu.in", 9.0, 8.5, 8.5, 8.5, 9.5, "Massive multi-campus scale, dedicated AI/ML departments, active industry tie-ups."),
    ("Amrita Vishwa Vidyapeetham", "https://www.amrita.edu", 9.0, 8.5, 8.5, 9.5, 8.5, "Dedicated AI research centres, strong robotics/AI publications, multi-campus."),
    ("Manipal Academy of Higher Education (MAHE)", "https://manipal.edu", 8.5, 9.0, 8.5, 8.5, 9.0, "MIT Manipal AI/DS programs, strong digital campus infrastructure and innovation centres."),
    ("Thapar Institute of Engineering & Technology", "https://www.thapar.edu", 8.5, 8.5, 8.5, 8.5, 8.0, "Experiential Learning Centre, AI/ML programs, NVIDIA/industry partnerships."),
    ("Shiv Nadar University", "https://snu.edu.in", 8.5, 8.5, 8.0, 9.0, 7.5, "Research-focused private university with strong CS/AI faculty and labs."),
    ("Plaksha University", "https://plaksha.edu.in", 9.0, 8.5, 8.5, 8.5, 6.5, "Tech-native curriculum built around AI/DS and robotics; smaller current student base."),
    ("Bennett University", "https://www.bennett.edu.in", 8.5, 8.5, 8.5, 7.5, 8.0, "NVIDIA DGX/AI labs publicized, strong industry-aligned CS curriculum."),
    ("Amity University Noida", "https://www.amity.edu", 8.0, 8.0, 8.0, 8.0, 9.5, "Very large private university network with dedicated AI institute and incubator."),
    ("LPU (Lovely Professional University)", "https://www.lpu.in", 8.0, 8.0, 8.0, 7.5, 9.5, "Massive student scale, industry-integrated B.Tech specializations."),
    ("Chandigarh University", "https://www.cuchd.in", 8.0, 8.0, 8.5, 7.5, 9.0, "IBM/Microsoft-backed labs, large engineering enrollment."),
    ("PES University", "https://pes.edu", 8.5, 8.0, 8.5, 8.0, 8.0, "Bengaluru tech ecosystem proximity, strong CS/AI placement and labs."),
    ("RV University", "https://rvu.edu.in", 8.0, 8.0, 8.0, 8.0, 7.5, "Strong Bengaluru industry connections and School of Computer Science & Engineering."),
    ("Kalinga Institute of Industrial Technology (KIIT)", "https://kiit.ac.in", 8.0, 8.0, 7.5, 8.0, 9.0, "Large campus, KIIT-TBI incubator, growing AI/DS intake."),
    ("Siksha 'O' Anusandhan (SOA)", "https://www.soa.ac.in", 7.5, 7.5, 7.5, 8.0, 8.5, "Strong NIRF standing, expanding CS and research labs."),
    ("Symbiosis International University", "https://www.siu.edu.in", 8.0, 8.0, 8.0, 7.5, 8.5, "Symbiosis Centre for Applied AI (SCAAI) and multi-disciplinary scale."),
    ("UPES Dehradun", "https://www.upes.ac.in", 8.0, 8.0, 8.0, 7.5, 8.0, "School of Computer Science with AI/Cloud specializations and industry partners."),
    ("NMIMS (Narsee Monjee)", "https://www.nmims.edu", 7.5, 8.0, 8.0, 7.5, 8.5, "MPSTME engineering programs, strong corporate network."),
    ("CHRIST (Deemed to be University)", "https://christuniversity.in", 7.5, 8.0, 7.5, 7.5, 8.5, "Large multi-campus university with Data Science/AI programs."),
    ("Jain (Deemed-to-be University)", "https://www.jainuniversity.ac.in", 7.5, 7.5, 7.5, 7.5, 8.5, "Bengaluru-based, active entrepreneurship cell and CS/AI tracks."),
    ("KL University", "https://www.kluniversity.in", 8.0, 7.5, 7.5, 7.5, 8.5, "Large engineering focus with AI/DS specializations."),
    ("Sathyabama Institute of Science and Technology", "https://www.sathyabama.ac.in", 7.5, 7.5, 7.5, 8.0, 8.0, "Active research centres and engineering programs."),
    ("Chitkara University", "https://www.chitkara.edu.in", 7.5, 7.5, 8.0, 7.5, 8.0, "Strong industry-linked engineering and innovation incubator."),
    ("Galgotias University", "https://www.galgotiasuniversity.edu.in", 7.5, 7.5, 7.5, 7.0, 8.5, "Large NCR engineering student base, AI/DS programs.")
]

rows = []
for name, url, s1, s2, s3, s4, s5, notes in UNIVERSITIES:
    total = round(
        s1 * WEIGHTS["ai_programs"] +
        s2 * WEIGHTS["digital_infra"] +
        s3 * WEIGHTS["industry_partners"] +
        s4 * WEIGHTS["research_innovation"] +
        s5 * WEIGHTS["scale_readiness"],
        2
    )
    rows.append({
        "University": name,
        "Official Website": url,
        "AI/ML Programs (25%)": s1,
        "Digital Infra (20%)": s2,
        "Industry Partners (20%)": s3,
        "Research & Innovation (20%)": s4,
        "Scale & Readiness (15%)": s5,
        "Weighted Score (/10)": total,
        "Public Evidence / Notes": notes
    })

rows.sort(key=lambda r: r["Weighted Score (/10)"], reverse=True)
for rank, r in enumerate(rows, start=1):
    r["Rank"] = rank

os.makedirs("research", exist_ok=True)
csv_path = os.path.join("research", "university_data.csv")
xlsx_path = os.path.join("research", "university_scoring.xlsx")
fieldnames = [
    "Rank", "University", "Official Website",
    "AI/ML Programs (25%)", "Digital Infra (20%)", "Industry Partners (20%)",
    "Research & Innovation (20%)", "Scale & Readiness (15%)",
    "Weighted Score (/10)", "Public Evidence / Notes"
]

with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

# Build styled Excel workbook
wb = Workbook()
header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF")

# Tab 1: 25 Private Universities
ws1 = wb.active
ws1.title = "25 Private Universities"
ws1.append(fieldnames)
for cell in ws1[1]:
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center", wrap_text=True)

for r in rows:
    ws1.append([r[k] for k in fieldnames])

col_widths = [8, 38, 32, 16, 16, 16, 18, 16, 16, 55]
for idx, width in enumerate(col_widths, start=1):
    ws1.column_dimensions[ws1.cell(1, idx).column_letter].width = width

# Tab 2: Scoring Methodology
ws2 = wb.create_sheet("Scoring Methodology")
ws2.append(["Criterion", "Weight", "What It Measures (1-10 Scale)"])
for cell in ws2[1]:
    cell.font = header_font
    cell.fill = header_fill

methodology_rows = [
    ("AI/ML Programs & Centres", "25%", "Availability of dedicated B.Tech/M.Tech AI & Data Science degrees, AI labs, and Centres of Excellence."),
    ("Digital & Compute Infrastructure", "20%", "Documented campus cloud/GPU labs, enterprise LMS, smart classrooms, and digital exam readiness."),
    ("Industry & Tech Partnerships", "20%", "Publicly announced collaborations with tech leaders (NVIDIA, Microsoft, IBM, AWS) for curriculum and labs."),
    ("Research & Innovation Ecosystem", "20%", "Active Technology Business Incubators (TBIs), AI research centres, and applied innovation output."),
    ("Scale & Campus Readiness", "15%", "Large engineering student base and multi-campus footprint suitable for a campus-wide AI rollout (e.g., Coding Pro).")
]
for m in methodology_rows:
    ws2.append(list(m))

ws2.column_dimensions["A"].width = 30
ws2.column_dimensions["B"].width = 12
ws2.column_dimensions["C"].width = 85

# Tab 3: Top 5 Analysis
ws3 = wb.create_sheet("Top 5 Analysis")
ws3.append(["Rank", "University", "Score (/10)", "Why It Ranked in the Top 5 for an AI-Enabled Campus"])
for cell in ws3[1]:
    cell.font = header_font
    cell.fill = header_fill

top5_reasons = [
    (1, rows[0]["University"], rows[0]["Weighted Score (/10)"],
     "Combines massive engineering scale with dedicated AI/DS programs, VIT-TBI startup incubation, and strong digital campus adoption—making it an ideal high-volume partner for AI-enabled exams, interviews, and Centres of Excellence."),
    (2, rows[1]["University"], rows[1]["Weighted Score (/10)"],
     "Home to APPCAIR (Centre for AI Research) with a deeply technical student culture and multi-campus reach, enabling rapid adoption of advanced on-device AI tools and research-grade deployments."),
    (3, rows[2]["University"], rows[2]["Weighted Score (/10)"],
     "Strong multi-campus footprint, dedicated AI/ML departments, and active corporate lab partnerships—offering high readiness for campus-wide AI skilling and job-prep platforms."),
    (4, rows[3]["University"], rows[3]["Weighted Score (/10)"],
     "Strongest applied AI and robotics research output among peers alongside multi-campus infrastructure, positioning it well for deep technical AI collaborations."),
    (5, rows[4]["University"], rows[4]["Weighted Score (/10)"],
     "MIT Manipal's established AI/DS curriculum, mature digital campus systems, and innovation ecosystem make it highly receptive to integrated AI-enabled campus upgrades.")
]
for t in top5_reasons:
    ws3.append(list(t))

ws3.column_dimensions["A"].width = 8
ws3.column_dimensions["B"].width = 38
ws3.column_dimensions["C"].width = 12
ws3.column_dimensions["D"].width = 90

wb.save(xlsx_path)
print("SUCCESS! Created:")
print(" -", csv_path)
print(" -", xlsx_path)