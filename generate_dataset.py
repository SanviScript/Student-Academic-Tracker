import pandas as pd
import random
import os

random.seed(42)

first_names = ['Ananya','Rohan','Priya','Kiran','Deepak','Sneha','Arjun','Pooja','Vikram','Meera',
                'Rahul','Divya','Aditya','Kavya','Suresh','Nisha','Rajesh','Swati','Manish','Lata',
                'Vivek','Anjali','Sanjay','Rekha','Nikhil','Bhavna','Harish','Sunita','Gaurav','Preeti',
                'Sachin','Jyoti','Ravi','Suman','Tushar','Geeta','Akash','Shweta','Mohit','Komal',
                'Varun','Pallavi','Shiv','Neha','Yash','Asha','Dev','Rita','Piyush','Chetna']
last_names = ['Sharma','Mehta','Iyer','Patel','Rao','Joshi','Nair','Singh','Kumar','Verma',
               'Gupta','Reddy','Shah','Mishra','Pandey','Chopra','Kapoor','Malhotra','Sinha','Agarwal',
               'Bhat','Pillai','Menon','Desai','Saxena','Tiwari','Chauhan','Yadav','Rajput','Kaur']
subjects = ['Mathematics','Data Structures','DBMS','Operating Systems','Computer Networks']
departments = ['Computer Science','Information Technology','Electronics','Mechanical','Civil']

rows = []
for i in range(240):
    fn = first_names[i % len(first_names)]
    ln = last_names[(i // len(first_names)) % len(last_names)]
    sem = random.choice([1,2,3,4])
    dept = random.choice(departments)
    att = random.randint(42, 97)
    marks = {s: random.randint(30, 98) for s in subjects}
    avg_marks = round(sum(marks.values()) / len(marks), 1)
    backlogs = random.randint(1,5) if att < 60 else (random.randint(0,2) if avg_marks < 50 else 0)
    cgpa = round(min(10.0, 4.0 + (avg_marks / 100) * 5.5 + random.uniform(-0.3, 0.5)), 2)
    eligible = att >= 75 and backlogs == 0 and cgpa >= 7.0
    row = {
        'Roll No': f'CS2{sem}{str(i+1).zfill(3)}',
        'Name': f'{fn} {ln}',
        'Semester': sem,
        'Department': dept,
        'Attendance (%)': att,
        **{f'{s} Marks': marks[s] for s in subjects},
        'Avg Internal Marks': avg_marks,
        'Backlogs': backlogs,
        'CGPA': cgpa,
        'Placement Eligible': 'Yes' if eligible else 'No',
        'Attendance Status': 'Safe' if att >= 75 else ('Warning' if att >= 60 else 'Critical'),
        'Risk Category': 'Low Risk' if eligible else ('Medium Risk' if att >= 60 and backlogs <= 1 else 'High Risk')
    }
    rows.append(row)

df = pd.DataFrame(rows)
df.to_excel('/home/claude/college_analytics/student_dataset.xlsx', index=False)
df.to_csv('/home/claude/college_analytics/student_dataset.csv', index=False)
print(f"Dataset generated: {len(df)} students")
print(df.head(3).to_string())
