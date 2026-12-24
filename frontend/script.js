const form = document.getElementById("searchForm");
const message = document.getElementById("message");
const resultsSection = document.getElementById("resultsSection");
const resultsBody = document.getElementById("resultsBody");
const exportBtn = document.getElementById("exportBtn");


let currentResults = [];

form.addEventListener("submit", async function(event) {
    event.preventDefault();

    const data = {
        gene: document.getElementById("gene").value.trim(),
        variant: document.getElementById("variant").value.trim(),
        classification: document.getElementById("classification").value,
        lab: document.getElementById("lab").value.trim(),
        year: document.getElementById("year").value.trim()
    };

    const currentYear = new Date().getFullYear();

    if (Object.values(data).every(value => value === "")) {
        message.textContent = "Please enter at least one search field.";
        return;
    }

     //Validate Gene
    if (data.gene !== "") {
        if (!/^[A-Za-z0-9_-]+$/.test(data.gene)) {
            message.textContent = "Please enter a valid gene name.";
            return;
        }
    }

    //Validate Variant / DNA Change
    if (data.variant !== "") {
        if (data.variant.length > 255) {
            message.textContent = "Variant must be 255 characters or less.";
            return;
        }
    }


    //Validate Classification
    if (data.classification !== "") {
        const allowedClassifications = [
            "Pathogenic",
            "Likely pathogenic",
            "Uncertain significance",
            "Likely benign",
            "Benign",
            "Conflicting classifications",
            "Risk factor",
            "Drug response",
            "Association",
            "Other"
        ];

        if (!allowedClassifications.some(value =>
            value.toLowerCase() === data.classification.toLowerCase()
        )) {
            message.textContent = "Please enter a valid classification.";
            return;
        }
    }

    //Validate Lab
    if (data.lab !== "") {
        if (data.lab.length > 255) {
            message.textContent = "Lab name must be 255 characters or less.";
            return;
        }
    }

    //Validate year
    if (data.year !== "") {
        if (!/^\d{4}$/.test(data.year) ||
            Number(data.year) < 1900 ||
            Number(data.year) > currentYear) {

            message.textContent = "Please enter a valid four-digit year.";
            return;
        }
    }

    try{

        const response = await fetch("/search", { 
            method: "POST",
            headers: {"Content-Type":
                "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if(!response.ok){
            message.textContent = result.error;
            return;
        }

        resultsBody.innerHTML = "";

        result.results.forEach(row => {
            const tr = document.createElement("tr");
            tr.innerHTML = `
                <td>${row.GeneSymbol}</td>
                <td>${row.VariantName}</td>
                <td>${row.Classification}</td>
                <td>${row.Lab}</td>
                <td>
                    ${row.Year ?? ""}
                    <button
                        class="details-btn"
                        data-scv="${row.SCV}">
                        Details
                    </button>
                </td>
            `;
            resultsBody.appendChild(tr);
        });

        resultsSection.hidden = false;
        currentResults = result.results;

    } catch (error){

        console.error(error);
        message.textContent = 
            "An error occurred while searching.";
    }

    exportBtn.addEventListener("click", () => {

        const gene = 
            document.getElementById("gene").value;

        const variant = 
            document.getElementById("variant").value;

        const classification = 
            document.getElementById("classification").value;

        const lab = 
            document.getElementById("lab").value;

        const year = 
            document.getElementById("year").value;

        const params = new URLSearchParams({
            gene,
            variant,
            classification,
            lab,
            year
        });  

        window.location.href = 
            `/export?${params.toString()}`;
    });
});

document.addEventListener("click", function(event) 
{
    if(event.target.classList.contains("details-btn"))
    {
        const scv = event.target.dataset.scv;

       window.location.href = `/details/${scv}`;
    }
        
});

