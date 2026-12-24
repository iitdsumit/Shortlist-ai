const API = "http://127.0.0.1:8000";

document.getElementById("loginForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const loginData = {
        email: document.getElementById("email").value,
        password: document.getElementById("password").value
    };

    try {
        const response = await fetch(`${API}/auth/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(loginData)
        });

        const result = await response.json();

        if (response.ok) {
            localStorage.setItem("access_token", result.access_token);

            alert("Login successful!");
            window.location.href = "dashboard.html";
        } else {
            document.getElementById("message").textContent =
                result.detail || "Invalid email or password";
        }

    } catch (error) {
        document.getElementById("message").textContent =
            "Unable to connect to server.";
    }
});