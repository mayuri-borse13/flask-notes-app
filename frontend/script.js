let token = localStorage.getItem("token");

// ---------------- SIGNUP ----------------
async function signup() {
    let email = document.getElementById("signupEmail").value;
    let password = document.getElementById("signupPassword").value;

    let res = await fetch("http://127.0.0.1:5000/api/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    });

    let data = await res.json();
    document.getElementById("signupMsg").innerText = data.message || data.error;
}

// ---------------- LOGIN ----------------
async function login() {
    let email = document.getElementById("loginEmail").value;
    let password = document.getElementById("loginPassword").value;

    let res = await fetch("http://127.0.0.1:5000/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    });

    let data = await res.json();
    document.getElementById("loginMsg").innerText = data.message || data.error;

    if (data.access_token) {
        token = data.access_token;
        localStorage.setItem("token", token);
        loadNotes();
    }
}

// ---------------- ADD NOTE ----------------
async function addNote() {
    let note = document.getElementById("noteText").value;

    let res = await fetch("http://127.0.0.1:5000/api/notes", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify({ content: note })
    });

    let data = await res.json();
    alert(data.message);
}


// ---------------- LOAD NOTES ----------------
async function loadNotes() {
    let res = await fetch("http://127.0.0.1:5000/api/notes", {
        method: "GET",
        headers: {
            "Authorization": "Bearer " + token
        }
    });

    let notes = await res.json();
    let list = document.getElementById("notesList");
    list.innerHTML = "";

    notes.forEach(note => {
        let li = document.createElement("li");
        li.innerHTML = `
            ${note.content}
            <button class="deleteBtn" onclick="deleteNote(${note.id})">X</button>
        `;
        list.appendChild(li);
    });
}

// ---------------- DELETE NOTE ----------------
async function deleteNote(id) {
    await fetch(`http://127.0.0.1:5000/api/notes/${id}`, {
        method: "DELETE",
        headers: {
            "Authorization": "Bearer " + token
        }
    });

    loadNotes();
}

// Load notes on page open if token exists
if (token) {
    loadNotes();
}
