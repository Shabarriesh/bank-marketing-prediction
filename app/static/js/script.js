/**
 * script.js — Frontend logic for the prediction form
 */

// Optional API base URL if frontend is hosted on a different origin than Flask
const API_BASE_URL = window.API_BASE_URL || "";

document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("prediction-form");
    const submitBtn = document.getElementById("submit-btn");
    const resetBtn = document.getElementById("reset-btn");
    const btnText = document.getElementById("btn-text");
    const btnLoading = document.getElementById("btn-loading");
    const resultSection = document.getElementById("result-section");
    const resultContent = document.getElementById("result-content");

    resetBtn.addEventListener("click", function () {
        form.reset();
        resultContent.innerHTML = "";
        resultSection.style.display = "none";
    });

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        // Collect raw 15 customer features
        const formData = {
            age: parseInt(document.getElementById("age").value, 10),
            job: document.getElementById("job").value,
            marital: document.getElementById("marital").value,
            education: document.getElementById("education").value,
            default: document.getElementById("default").value,
            balance: parseInt(document.getElementById("balance").value, 10),
            housing: document.getElementById("housing").value,
            loan: document.getElementById("loan").value,
            contact: document.getElementById("contact").value,
            day: parseInt(document.getElementById("day").value, 10),
            month: document.getElementById("month").value,
            campaign: parseInt(document.getElementById("campaign").value, 10),
            pdays: parseInt(document.getElementById("pdays").value, 10),
            previous: parseInt(document.getElementById("previous").value, 10),
            poutcome: document.getElementById("poutcome").value,
        };

        // Show loading state
        submitBtn.disabled = true;
        btnText.textContent = "Predicting...";
        btnLoading.style.display = "inline-block";
        resultSection.style.display = "none";

        try {
            const response = await fetch(`${API_BASE_URL}/predict`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(formData),
            });

            const data = await response.json();

            if (response.ok) {
                displayResult(data);
            } else {
                displayError(data);
            }
        } catch (error) {
            displayError({
                error: "Could not connect to the server. Please make sure the Flask app is running.",
            });
        } finally {
            submitBtn.disabled = false;
            btnText.textContent = "Predict Subscription";
            btnLoading.style.display = "none";
        }
    });

    function displayResult(data) {
        const isSubscriber = data.prediction === "yes";
        const icon = isSubscriber ? "✅" : "❌";
        const cssClass = isSubscriber ? "result-success" : "result-failure";
        const label = isSubscriber ? "Likely to Subscribe" : "Unlikely to Subscribe";

        resultContent.innerHTML = "";

        const box = document.createElement("div");
        box.className = cssClass;

        const iconEl = document.createElement("div");
        iconEl.className = "result-icon";
        iconEl.textContent = icon;

        const predEl = document.createElement("div");
        predEl.className = "result-prediction";
        predEl.textContent = label;

        const probEl = document.createElement("div");
        probEl.className = "result-probability";
        probEl.innerHTML = "Subscription Probability: <strong></strong>";
        probEl.querySelector("strong").textContent = `${data.subscribe_probability}%`;

        const msgEl = document.createElement("div");
        msgEl.className = "result-message";
        msgEl.textContent = data.message;

        box.append(iconEl, predEl, probEl, msgEl);
        resultContent.appendChild(box);

        resultSection.style.display = "block";
        resultSection.scrollIntoView({ behavior: "smooth" });
    }

    function displayError(data) {
        resultContent.innerHTML = "";

        const box = document.createElement("div");
        box.className = "result-error";

        const iconEl = document.createElement("div");
        iconEl.className = "result-icon";
        iconEl.textContent = "⚠️";

        const titleEl = document.createElement("div");
        titleEl.className = "result-prediction";
        titleEl.textContent = "Prediction Failed";

        const msgEl = document.createElement("div");
        msgEl.className = "result-message";
        msgEl.textContent = data.error || "An unknown error occurred.";

        box.append(iconEl, titleEl, msgEl);

        if (Array.isArray(data.details) && data.details.length > 0) {
            const list = document.createElement("ul");
            list.style.textAlign = "left";
            list.style.marginTop = "10px";
            list.style.paddingLeft = "20px";
            data.details.forEach(function (detail) {
                const li = document.createElement("li");
                li.textContent = detail;
                list.appendChild(li);
            });
            box.appendChild(list);
        }

        resultContent.appendChild(box);
        resultSection.style.display = "block";
        resultSection.scrollIntoView({ behavior: "smooth" });
    }
});
