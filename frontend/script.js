
async function registerParticipant() {
    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const result = document.getElementById("registrationResult");

    if (!name || !email) {
        result.textContent = "Please enter name and email.";
        return;
    }

    try {
        const response = await fetch("/api/participants", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name, email })
        });

        const data = await response.json();

        result.textContent = response.ok
            ? "Registration successful! Your code: " + data.participant_code
            : data.message;

        if (response.ok) {
            document.getElementById("name").value = "";
            document.getElementById("email").value = "";
            await refreshDashboard();
        }
    } catch (error) {
        result.textContent = "Unable to connect to server.";
    }
}

async function createSession() {
    const session_name =
        document.getElementById("sessionName").value.trim();
    const capacity = document.getElementById("capacity").value;
    const result = document.getElementById("sessionResult");

    if (!session_name || !capacity) {
        result.textContent = "Enter session name and capacity.";
        return;
    }

    try {
        const response = await fetch("/api/sessions", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ session_name, capacity })
        });

        const data = await response.json();

        result.textContent = response.ok
            ? "Session created! Session ID: " + data.session_id
            : data.message;

        if (response.ok) {
            document.getElementById("sessionName").value = "";
            document.getElementById("capacity").value = "";
            await refreshDashboard();
        }
    } catch (error) {
        result.textContent = "Unable to connect to server.";
    }
}

async function checkIn() {
    const participant_code =
        document.getElementById("participantCode").value.trim();
    const session_id = document.getElementById("sessionId").value;
    const result = document.getElementById("checkinResult");

    if (!participant_code || !session_id) {
        result.textContent = "Enter participant code and session ID.";
        return;
    }

    try {
        const response = await fetch("/api/checkin", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ participant_code, session_id })
        });

        const data = await response.json();
        result.textContent = data.message;

        if (response.ok) {
            document.getElementById("participantCode").value = "";
            document.getElementById("sessionId").value = "";
        }

        await refreshDashboard();
    } catch (error) {
        result.textContent = "Unable to connect to server.";
    }
}

async function loadParticipants() {
    const container = document.getElementById("participantList");

    try {
        const response = await fetch("/api/participants");
        const participants = await response.json();

        if (!participants.length) {
            container.textContent = "No participants registered yet.";
            return;
        }

        container.innerHTML = participants.map(p => `
            <p>
                <strong>${escapeHTML(p.name)}</strong>
                — ${escapeHTML(p.email)}
                — Code: <strong>${escapeHTML(p.participant_code)}</strong>
            </p>
        `).join("");
    } catch (error) {
        container.textContent = "Unable to load participants.";
    }
}

async function loadAttendance() {
    const container = document.getElementById("attendanceList");

    try {
        const [sessionResponse, checkinResponse] = await Promise.all([
            fetch("/api/sessions"),
            fetch("/api/checkin")
        ]);

        const sessions = await sessionResponse.json();
        const checkins = await checkinResponse.json();

        if (!sessions.length) {
            container.textContent = "No sessions created yet.";
            return;
        }

        container.innerHTML = sessions.map(session => {
            const count = checkins.filter(
                c => Number(c.session) === Number(session.id)
            ).length;

            return `
                <p>
                    <strong>${escapeHTML(session.session_name)}</strong>
                    — Attendance: ${count}/${session.capacity}
                </p>
            `;
        }).join("");
    } catch (error) {
        container.textContent = "Unable to load attendance.";
    }
}

async function refreshDashboard() {
    try {
        const [participantResponse, checkinResponse, sessionResponse] =
            await Promise.all([
                fetch("/api/participants"),
                fetch("/api/checkin"),
                fetch("/api/sessions")
            ]);

        const participants = await participantResponse.json();
        const checkins = await checkinResponse.json();
        const sessions = await sessionResponse.json();

        const totalCapacity = sessions.reduce(
            (sum, session) => sum + Number(session.capacity), 0
        );

        document.getElementById("totalParticipants").textContent =
            participants.length;

        document.getElementById("totalCheckins").textContent =
            checkins.length;

        document.getElementById("availableSeats").textContent =
            Math.max(0, totalCapacity - checkins.length);

        await loadParticipants();
        await loadAttendance();

    } catch (error) {
        console.error("Dashboard refresh failed:", error);
    }
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

// AUTOMATIC LIVE UPDATE
window.addEventListener("DOMContentLoaded", () => {
    refreshDashboard();

    setInterval(refreshDashboard, 5000);
});
