const API = "http://127.0.0.1:8000";

document.getElementById("registerForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const studentData = {
        name: document.getElementById("name").value,
        email: document.getElementById("email").value,
        password: document.getElementById("password").value,
        cgpa: parseFloat(document.getElementById("cgpa").value),
        branch: document.getElementById("branch").value || null,
        college: document.getElementById("college").value || null,
        graduation_year: document.getElementById("graduation_year").value
            ? parseInt(document.getElementById("graduation_year").value)
            : null
    };

    try {
        const response = await fetch(`${API}/students/register`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(studentData)
        });

        const result = await response.json();

        if (response.ok) {
            alert("Registration successful! Please login.");
            window.location.href = "login.html";
        } else {
            document.getElementById("message").textContent =
                result.detail || "Registration failed";
        }

    } catch (error) {
        document.getElementById("message").textContent =
            "Unable to connect to server.";
    }
});