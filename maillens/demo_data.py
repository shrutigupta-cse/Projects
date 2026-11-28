"""Sample emails for demo mode. [+N] inside a body becomes the date N days from today."""
import re
from datetime import datetime, timedelta

M = lambda name, local: f"{name} <{local}@mitwpu.edu.in>"
ROWS = [
 (0, 9, M("Accounts Section", "fees"), "Semester fee payment deadline", "Dear Student, the semester tuition fee must be paid on or before [+5]. Late payments attract a fine of ₹500 per day. Pay on the MITWPU portal or at the accounts counter between 10:00 AM and 4:00 PM."),
 (0, 10, M("IT Services", "itsupport"), "Campus Wi-Fi maintenance tonight", "The campus network will be down from 11:00 PM to 2:00 AM on [+0] for upgrades. Please save your work and plan lab submissions accordingly."),
 (0, 11, M("Sports Department", "sports"), "Inter-college cricket & football trials", "Trials for the MITWPU inter-college teams are on [+3] at 4:00 PM at the main ground. Bring your ID card and sports kit."),
 (0, 13, M("Cultural Committee", "culturals"), "Auditions for Tarang annual fest", "Singers, dancers and actors are invited to audition on [+4] at 3:00 PM in the main auditorium. Clubs can register a group entry too."),
 (0, 15, M("Prof. Mehta", "mehta"), "Assignment 3 submission: Data Structures", "Assignment 3 is due on [+2] by 11:59 PM on the LMS. Late submissions lose 10% marks per day."),
 (1, 8, M("HOD Computer Engineering", "hodcs"), "Guest lecture: Cloud Computing in industry", "An industry expert will speak on [+6] at 11:00 AM in Seminar Hall 2. Attendance is compulsory for third-year students."),
 (1, 10, M("Training & Placement Cell", "placements"), "Infosys campus drive: eligibility & schedule", "Infosys will hold an on-campus drive on [+12]. The aptitude test starts at 10:30 AM. Eligible students must have no active backlogs and should update their resumes on the portal."),
 (1, 12, "LinkedIn <notifications@linkedin.com>", "5 people viewed your profile this week", "See who is looking at your profile and discover jobs recommended for you. Upgrade to Premium to see everyone."),
 (1, 14, M("Hostel Office", "hostel"), "Hostel fees instalment due", "The second instalment of hostel fees is due by [+8]. Please pay at the accounts office and keep the receipt for room allotment."),
 (1, 18, M("Coding Club", "codingclub"), "HackWPU 2026: registrations open", "Join our 24-hour hackathon on [+9] starting 9:00 AM. Teams of 2-4. Register before [+6]. Prizes worth ₹1,00,000. Clubs members get early access."),
 (2, 9, M("Examination Cell", "exams"), "End-semester exam timetable released", "The MITWPU end-semester examination timetable is out. Exams begin on [+20]. Hall tickets will be issued from [+15]."),
 (2, 11, "Swiggy <offers@swiggy.in>", "40% off your next order, tonight only", "Craving something? Use the code at checkout and enjoy up to 40% off on your favourite restaurants."),
 (2, 13, M("Student Council", "council"), "Student council elections: nominations open", "Nominations for the MITWPU student council close on [+5] at 5:00 PM. Submit the form to the Dean of Student Affairs."),
 (2, 16, M("Sports Department", "sports"), "Annual Sports Day schedule", "Sports Day will be held on [+14] from 8:00 AM at the main ground. Track events begin at 9:00 AM. Register your events with your class representative."),
 (2, 20, "Amazon Deals <deals@amazon.in>", "Mega sale: up to 70% off", "Grab headphones, backpacks and more at massive discounts. Offers end soon. Terms and conditions apply."),
 (3, 10, M("Scholarship Office", "scholarships"), "Merit scholarship applications close soon", "Applications for the merit scholarship close on [+4] at 5:00 PM. Attach your marksheets and income certificate. Late applications will not be considered."),
 (3, 12, "GitHub <noreply@github.com>", "Security alert: dependency vulnerability", "A dependency in one of your repositories has a known vulnerability. Review the alert and update the package."),
 (3, 15, M("Football Club", "football"), "Practice match vs COEP this week", "We play COEP on [+3] at 6:30 AM at their ground. The bus leaves from the main gate at 5:45 AM. Sports kit is mandatory."),
 (3, 17, "NPTEL <noreply@nptel.ac.in>", "Exam registration for Jan-Apr courses", "Register for the certification exam by [+9]. Exams will be conducted on [+40]. The fee is ₹1,000 per course."),
 (4, 8, M("Photography Club", "photoclub"), "Club recruitment: weekend photo walk", "We are recruiting! Join our photo walk on [+6] at 7:00 AM near the campus lake. Phones and cameras both welcome."),
 (4, 11, M("Training & Placement Cell", "placements"), "Resume workshop with alumni", "Alumni from top firms will review resumes on [+5] at 2:00 PM in Room 204. Bring a printed copy for the placements round."),
 (4, 14, M("Central Library", "library"), "Overdue book reminder", "The book 'Introduction to Algorithms' is overdue. Please return it by [+1] to avoid a fine."),
 (4, 19, "Rohan <rohan.k@gmail.com>", "Project meeting tomorrow?", "Can we meet on [+1] at 5:30 PM in the library to finish the project report? Bring your part of the code."),
 (5, 9, M("Accounts Section", "fees"), "Fee receipt: Semester 5", "Your fee payment has been received. The receipt is attached to this email. Thank you."),
 (5, 12, M("Registrar Office", "registrar"), "Bonafide certificate ready", "Your bonafide certificate is ready. Collect it from the administrative office by [+4] between 10:00 AM and 1:00 PM."),
 (5, 16, M("Dr. Kulkarni", "kulkarni"), "Mid-sem results published", "Mid-semester exam results are on the portal. Re-evaluation requests will be accepted until [+3]. Contact me for guidance."),
 (6, 9, M("Robotics Club", "robotics"), "Workshop: build your first line-follower", "Hands-on workshop on [+10] at 10:00 AM in the Innovation Lab. Limited seats for club members and beginners."),
 (6, 11, M("International Office", "international"), "Exchange programme info session", "Learn about semester exchange options at MITWPU partner universities. Session on [+7] at 4:00 PM in Room 301."),
 (6, 15, M("Alumni Cell", "alumni"), "Alumni meet 2026", "Join us for the annual alumni meet on [+21] at 5:00 PM on campus. Current students are welcome to network."),
 (8, 10, M("Training & Placement Cell", "placements"), "TCS NQT registration reminder", "The last date to register for TCS NQT is [+6]. Placements eligibility requires registration on the official site."),
 (9, 13, M("Accounts Section", "fees"), "Late fee waiver requests", "Students who missed the deadline can apply for a late fee waiver until [+2]. Attach a reason letter signed by your guardian."),
 (10, 10, M("NSS Unit", "nss"), "Blood donation camp on campus", "Join the NSS blood donation camp on [+5] from 9:00 AM to 3:00 PM. Clubs and student groups are encouraged to participate."),
 (11, 16, "GDSC MITWPU <gdsc@mitwpu.edu.in>", "Android study jam: register now", "Learn Android development with Kotlin on [+8] at 3:30 PM. Open to all clubs and branches. Bring your laptop."),
 (12, 11, M("Dean Academics", "dean"), "Academic calendar updated", "The revised academic calendar is on the portal. Classes resume on [+3] after the break. The exam schedule is unchanged."),
 (14, 9, M("Sports Department", "sports"), "Basketball tournament registration", "Register your team for the inter-department basketball tournament by [+10] at 5:00 PM. The sports committee will confirm fixtures."),
 (15, 12, "Coursera <no-reply@coursera.org>", "Your certificate is ready", "Congratulations on completing the course! Download your certificate and share it on LinkedIn."),
 (18, 14, M("Scholarship Office", "scholarships"), "Scholarship disbursement update", "The merit scholarship amount will be credited to your bank account on [+6]. Check your account details on the portal."),
 (20, 11, M("E-Cell", "ecell"), "E-Summit pitch competition", "Pitch your startup idea on [+12] at 10:00 AM. Winners get seed funding and mentorship. Clubs can send one team each."),
 (22, 9, M("Training & Placement Cell", "placements"), "Summer 2027 internship opportunities", "Internship listings are now open on the placements portal. Apply before [+15]. Fees for the pre-placement training are waived."),
 (27, 10, M("Hostel Office", "hostel"), "Mess menu update", "The hostel mess menu has been revised based on student feedback. The new menu is on the notice board."),
]

def demo_emails(days):
    now = datetime.now().replace(second=0, microsecond=0)
    fill = lambda t: re.sub(r"\[\+(\d+)\]", lambda m: (now + timedelta(days=int(m.group(1)))).strftime("%d %B %Y"), t)
    out = []
    for i, (n, h, frm, subj, body) in enumerate(ROWS):
        dt = (now - timedelta(days=n)).replace(hour=min(h, now.hour) if n == 0 else h, minute=15)
        if now - dt <= timedelta(days=days):
            out.append({"id": f"demo{i}", "from": frm, "subject": subj, "date": dt.isoformat(), "body": fill(body)})
    return out
