document.getElementById('summarize-form').addEventListener('submit', async function (event) {
    event.preventDefault(); // Prevent form from reloading the page

    let inputType = document.getElementById('input-type').value;
    let text = document.getElementById('text').value.trim();

    // Only handle plain text input (input_type === "1")
    if (inputType !== "1" || !text) {
        alert("Please enter valid plain text.");
        return;
    }

    let formData = new FormData();
    formData.append('input_type', inputType);
    formData.append('text', text);

    try {
        const response = await fetch('/summarize', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();

        if (response.ok) {
            document.getElementById('result').style.display = 'block';
            document.getElementById('summary-text').innerText = result.summary;
            // document.getElementById('original-word-count').innerText = result.original_word_count;
            // document.getElementById('summary-word-count').innerText = result.summary_word_count;
        } else {
            throw new Error(result.error || "An error occurred.");
        }

    } catch (error) {
        console.error("Error:", error);
        document.getElementById('error-message').style.display = 'block';
        document.getElementById('error-message').innerText = error.message;
    }
});
