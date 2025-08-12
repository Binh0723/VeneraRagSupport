async function sendToBackend() {
    const userInput = document.getElementById('user-input');
    const answerField = document.getElementById('answer-field');
    const sendBtn = document.getElementById('send-btn');
    const status = document.getElementById('status');
    
    const message = userInput.value.trim();
    
    if (message === '') {
        status.textContent = 'Please enter a message first';
        status.style.color = '#f44336';
        return;
    }
    
    // Disable button and show loading state
    sendBtn.disabled = true;
    sendBtn.textContent = 'Sending...';
    status.textContent = 'Sending to backend...';
    status.style.color = '#2196F3';
    
    try {
        const response = await fetch('http://localhost:8000/query', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query: message })
        });
        
        if (response.ok) {
            const data = await response.json();
            answerField.value = data.answer || 'Response received from backend';
            status.textContent = 'Successfully sent to backend!';
            status.style.color = '#4CAF50';
        } else {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
    } catch (error) {
        console.error('Error sending to backend:', error);
        answerField.value = 'Error: Could not connect to backend server';
        status.textContent = 'Error connecting to backend';
        status.style.color = '#f44336';
    } finally {
        // Re-enable button
        sendBtn.disabled = false;
        sendBtn.textContent = 'Send to Backend';
    }
}

function copyAnswer() {
    const answerField = document.getElementById('answer-field');
    const copyBtn = document.getElementById('copy-btn');
    
    if (answerField.value.trim() === '') {
        return; // Don't copy if answer is empty
    }
    
    // Copy text to clipboard
    navigator.clipboard.writeText(answerField.value).then(function() {
        // Change button text temporarily to show success
        const originalText = copyBtn.textContent;
        copyBtn.textContent = 'Copied!';
        copyBtn.style.backgroundColor = '#45a049';
        
        // Reset button after 1.5 seconds
        setTimeout(function() {
            copyBtn.textContent = originalText;
            copyBtn.style.backgroundColor = '#4CAF50';
        }, 1500);
    }).catch(function(err) {
        console.error('Failed to copy text: ', err);
        // Fallback for older browsers
        answerField.select();
        document.execCommand('copy');
    });
}

// Add event listeners when the DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Add click event listener to send button
    const sendBtn = document.getElementById('send-btn');
    if (sendBtn) {
        sendBtn.addEventListener('click', sendToBackend);
    }
    
    // Add click event listener to copy button
    const copyBtn = document.getElementById('copy-btn');
    if (copyBtn) {
        copyBtn.addEventListener('click', copyAnswer);
    }
}); 