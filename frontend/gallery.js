const gallery = document.getElementById("gallery");
const modal = document.getElementById("memoryModal");
const closeModal = document.getElementById("closeModal");

const modalImage = document.getElementById("modalImage");
const modalTitle = document.getElementById("modalTitle");
const modalCaption = document.getElementById("modalCaption");
const modalDescription = document.getElementById("modalDescription");
const modalDate = document.getElementById("modalDate");

// Fetch memories from backend
async function fetchMemories() {
    try {
        const response = await fetch("http://localhost:8000/memories");
        const memories = await response.json();

        if (memories.length === 0) {
            gallery.innerHTML = "<p>No memories yet.</p>";
            return;
        }

        memories.forEach(memory => {
            const card = document.createElement("div");
            card.className = "memory-card";

            card.innerHTML = `
                <img src="${memory.imageUrl}" alt="Memory Image">
                <div class="card-body">
                    <h3>${memory.title}</h3>
                    <p>${memory.caption || ""}</p>
                </div>
            `;

            card.addEventListener("click", () => openModal(memory));
            gallery.appendChild(card);
        });

    } catch (error) {
        console.error("Failed to fetch memories:", error);
        gallery.innerHTML = "<p>Error loading memories.</p>";
    }
}

// Open modal
function openModal(memory) {
    modalImage.src = memory.imageUrl;
    modalTitle.textContent = memory.title;
    modalCaption.textContent = memory.caption || "";
    modalDescription.textContent = memory.description;

    const date = new Date(memory.createdAt.seconds * 1000);
    modalDate.textContent = `Saved on ${date.toDateString()}`;

    modal.style.display = "flex";
}

// Close modal
closeModal.addEventListener("click", () => {
    modal.style.display = "none";
});

// Close modal on background click
modal.addEventListener("click", (e) => {
    if (e.target === modal) {
        modal.style.display = "none";
    }
});

// Load memories on page load
fetchMemories();
