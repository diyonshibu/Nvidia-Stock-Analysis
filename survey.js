let csvData = localStorage.getItem("csvData") || "Name,Age,Gender,Invest\n";

// Adding an event listener to handle form submission
document.getElementById('dataForm').addEventListener('submit', function (event) {
    event.preventDefault(); // here im preventing the default form submission behavior 

    // here im retrieving the form values for name, age, gender, and investment choice
    const name = document.getElementById('name').value.trim();
    const age = document.getElementById('age').value;
    const gender = document.getElementById('gender').value;
    const invest = document.getElementById('invest').value;
    const survey_response = document.getElementById('survey_response');

    // here im checking if all the data fields are filled out
    if (!name || !age || !gender || !invest) {
        alert('All fields must be filled!'); // if all fields are not filled out, an alert is raised
        return; // if any field is missing, the function stops here
    }

    // here im checking if the name only contains letters
    if (!/^[a-zA-Z ]+$/.test(name)) {
        alert('Please enter a valid name (letters only).'); // if the name contains non-letter characters, an alert is raised
        return;
    }

    // this code checks if the age that is entered is a valid number and between 1 and 120
    if (age < 1 || age > 120) {
        alert('Please enter a valid age between 1 and 120.'); // if the age is not in the valid range, an alert is raised
        return;
    }

    // here im appending the new data to the CSV data
    csvData += `${name},${age},${gender},${invest}\n`;
    // IMm then storing the updated CSV data to localStorage
    localStorage.setItem("csvData", csvData);

    // Show thank you message
    survey_response.style.display = 'block';
    // here the download button is shown after the form submission
    document.getElementById('downloadBtn').style.display = 'inline-block';
    // resets input fields after submission
    document.getElementById('dataForm').reset();

    // Hides the survey response message after 3 seconds
    setTimeout(() => {
        survey_response.style.display = 'none';
    }, 3000);
});

// Adding an event listener to handle CSV file download
document.getElementById('downloadBtn').addEventListener('click', function () {
    // Create a Blob and trigger download
    const blob = new Blob([csvData], { type: 'text/csv' });
    // this creates a new URL from the Blob object that can be used to reference the data
    const url = URL.createObjectURL(blob);
    // here im creating a new anchor element
    const a = document.createElement('a');
    // here i am setting a href anchor to the URL created from the Blob
    a.href = url;
    // Here i am setting the download attribute to the filename 'Survey.csv'
    a.download = 'survey.csv';
    // this appends the anchor element to the body of the document
    document.body.appendChild(a);
    a.click();
    // here i am removing the anchor element from the body of the document after the download is triggered
    document.body.removeChild(a);
});

// If data already exists, show download button
if (csvData.length > "Name,Age,Gender,Invest\n".length) {
    document.getElementById('downloadBtn').style.display = 'inline-block'; // if the CSV data is bigger than the original CSV header, the download button is shown
}
