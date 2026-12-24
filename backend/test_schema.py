from app.schemas.student import StudentCreate

student = StudentCreate(
    name="Sumit",
    email="sumit@example.com",
    password="mypassword123",
    cgpa=15,
    branch="Production Engineering",
    college="IIT Delhi",
    graduation_year=2027
)

print(student.model_dump())