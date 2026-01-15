// ----------------------------
// IMAGE UPLOAD PREVIEW
// ----------------------------

const imageUpload = document.querySelector('.image-upload');
const imageInput = document.getElementById('imageInput');
const imagePreview = document.getElementById('imagePreview');
const uploadText = document.getElementById('uploadText');

imageUpload.addEventListener('click', () => {
    imageInput.click();
});

imageInput.addEventListener('change', () => {
    const file = imageInput.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = () => {
            imagePreview.src = reader.result;
            imagePreview.style.display = 'block';
            uploadText.style.display = 'none';
        };
        reader.readAsDataURL(file);
    }
});


// ----------------------------
// MOOD SELECTION
// ----------------------------

const moods = document.querySelectorAll('.mood');
let selectedMood = "";

moods.forEach(mood => {
    mood.addEventListener('click', () => {
        moods.forEach(m => m.classList.remove('active'));
        mood.classList.add('active');
        selectedMood = mood.textContent;
    });
});


// ----------------------------
// FORM SUBMISSION → BACKEND
// ----------------------------

const form = document.getElementById("memoryForm");

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const title = document.getElementById("title").value;
    const description = document.getElementById("description").value;
    const imageFile = imageInput.files[0];

    if (!imageFile) {
        alert("Please upload an image");
        return;
    }

    // Temporary caption (AI will replace this later)
    const caption = "My memory";

    const formData = new FormData();
    formData.append("title", title);
    formData.append("description", description);
    formData.append("caption", caption);
    formData.append("mood", selectedMood);
    formData.append("image", imageFile);

    try {
        const response = await fetch("http://localhost:8000/memory", {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            throw new Error("Failed to save memory");
        }

        const result = await response.json();
        console.log("Saved:", result);

        alert("✅ Memory saved successfully!");

        // Reset form UI
        form.reset();
        imagePreview.style.display = "none";
        uploadText.style.display = "block";
        moods.forEach(m => m.classList.remove('active'));
        selectedMood = "";

    } catch (error) {
        console.error("Error saving memory:", error);
        alert("❌ Failed to save memory");
    }
});
