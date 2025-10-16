const emailInput = document.getElementById('email');
const dataSourceSelect = document.getElementById('dataSource');
const lookupBtn = document.getElementById('lookupBtn');
const resultContainer = document.getElementById('resultContainer');
const errorEl = document.getElementById('error');

lookupBtn.addEventListener('click', async () => {
  const email = emailInput.value.trim();
  const dataSource = dataSourceSelect.value;

  // Clear old results and errors
  resultContainer.innerHTML = '';
  errorEl.textContent = '';
  errorEl.classList.remove('error');

  // Basic email validation
  if (!email || !/\S+@\S+\.\S+/.test(email)) {
    errorEl.textContent = '⚠️ Please enter a valid email.';
    errorEl.classList.add('error');
    return;
  }

  // Set loading state
  lookupBtn.textContent = 'Looking up...';
  lookupBtn.disabled = true;
  lookupBtn.style.transform = 'scale(1)'; // Reset button scale

  try {
    const response = await fetch('http://127.0.0.1:8000/api/employee-lookup', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, dataSource }),
    });

    const result = await response.json();

    // Handle response based on status
   if (result.status === "success") {
  const approvedItemsList = result.approved_items
    .map(item => `<li class="card-item">${item}</li>`)
    .join("");

  resultContainer.innerHTML = `
    <div class="card">
      <h2>✅ Employee Lookup Result</h2>
      <p><strong>Name:</strong> ${result.employee_name}</p>
      <p><strong>Email:</strong> ${result.employee_email}</p>
      <p><strong>Department:</strong> ${result.department}</p>
      <p><strong>Designation:</strong> ${result.designation}</p>
      <p><strong>Purchase Limit:</strong> $${result.purchase_limit}</p>
      <h3>Approved Items:</h3>
      <ul>${approvedItemsList}</ul>
    </div>
  `;
}
else {
      errorEl.textContent = result.message || '❌ No employee found with that email.';
      errorEl.classList.add('error');
    }
  } catch (error) {
    console.error('Lookup error:', error);
    errorEl.textContent = '⚠️ Failed to connect to the server. Please try again later.';
    errorEl.classList.add('error');
  } finally {
    // Restore button state
    lookupBtn.textContent = 'Lookup';
    lookupBtn.disabled = false;
  }
});

// Add zoom effect on button hover (matching your CSS)
lookupBtn.addEventListener('mouseover', () => {
  lookupBtn.style.transform = 'scale(1.15)';
});
lookupBtn.addEventListener('mouseout', () => {
  lookupBtn.style.transform = 'scale(1)';
});
