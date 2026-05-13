// ===== Helpers =====

function showNotification(message, type = 'success') {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.className = `notification ${type} show`;
    setTimeout(() => notification.classList.remove('show'), 3000);
}

async function postJSON(url, body) {
    const response = await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
    });
    return response.json();
}

// ===== Tabs =====

document.querySelectorAll('.tab-button').forEach(button => {
    button.addEventListener('click', () => {
        document.querySelectorAll('.tab-button').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        button.classList.add('active');
        document.getElementById(`tab-${button.dataset.tab}`).classList.add('active');
    });
});

// ===== Cipher tab — show/hide key field based on selected cipher =====

const cipherSelect = document.getElementById('cipherSelect');
const cipherKey = document.getElementById('cipherKey');
const keyRow = document.getElementById('keyRow');
const cipherDescription = document.getElementById('cipherDescription');

function updateCipherUI() {
    const opt = cipherSelect.options[cipherSelect.selectedIndex];
    const requiresKey = opt.dataset.requiresKey === 'true';
    keyRow.style.display = requiresKey ? 'flex' : 'none';
    cipherDescription.textContent = opt.dataset.description || '';
}
cipherSelect.addEventListener('change', updateCipherUI);
updateCipherUI();

// ===== Cipher encrypt/decrypt =====

async function runCipher(operation) {
    const cipher = cipherSelect.value;
    const text = document.getElementById('cipherInput').value;
    const key = cipherKey.value;
    const output = document.getElementById('cipherOutput');

    if (!text) {
        showNotification('Please enter input text', 'error');
        return;
    }

    try {
        const data = await postJSON(`/api/${operation}`, { cipher, text, key });
        if (data.success) {
            output.value = data.result;
            showNotification(`${operation} succeeded`, 'success');
        } else {
            output.value = '';
            showNotification(`Error: ${data.error}`, 'error');
        }
    } catch (e) {
        showNotification('Request failed', 'error');
    }
}

// ===== RSA =====

async function rsaGenerate() {
    const keySize = parseInt(document.getElementById('rsaKeySize').value, 10);
    const exponent = parseInt(document.getElementById('rsaExponent').value, 10);

    showNotification('Generating keys...', 'success');
    try {
        const data = await postJSON('/api/rsa/generate', { key_size: keySize, exponent });
        if (data.success) {
            document.getElementById('rsaPublicKey').value = data.public_key;
            document.getElementById('rsaPrivateKey').value = data.private_key;
            showNotification('RSA keys generated', 'success');
        } else {
            showNotification(`Error: ${data.error}`, 'error');
        }
    } catch (e) {
        showNotification('Key generation failed', 'error');
    }
}

async function rsaEncrypt(visualize) {
    const plaintext = document.getElementById('rsaPlaintext').value;
    const publicKey = document.getElementById('rsaPublicKey').value;
    if (!plaintext || !publicKey) {
        showNotification('Enter plaintext and generate a key first', 'error');
        return;
    }

    try {
        if (visualize) {
            const data = await postJSON('/api/rsa/encrypt-visualize', { plaintext, public_key: publicKey });
            if (data.success) {
                document.getElementById('rsaCiphertext').value = data.ciphertext;
                displayVisualization(data.steps);
                showNotification('Encrypted with visualization', 'success');
            } else {
                showNotification(`Error: ${data.error}`, 'error');
            }
        } else {
            const data = await postJSON('/api/encrypt', { cipher: 'rsa', text: plaintext, key: publicKey });
            if (data.success) {
                document.getElementById('rsaCiphertext').value = data.result;
                document.getElementById('visualizationContainer').style.display = 'none';
                showNotification('Encrypted', 'success');
            } else {
                showNotification(`Error: ${data.error}`, 'error');
            }
        }
    } catch (e) {
        showNotification('Encryption failed', 'error');
    }
}

async function rsaDecrypt() {
    const ciphertext = document.getElementById('rsaDecryptInput').value;
    const privateKey = document.getElementById('rsaPrivateKey').value;
    if (!ciphertext || !privateKey) {
        showNotification('Provide ciphertext and a private key', 'error');
        return;
    }

    try {
        const data = await postJSON('/api/decrypt', { cipher: 'rsa', text: ciphertext, key: privateKey });
        if (data.success) {
            document.getElementById('rsaDecryptedText').value = data.result;
            showNotification('Decrypted', 'success');
        } else {
            showNotification(`Error: ${data.error}`, 'error');
        }
    } catch (e) {
        showNotification('Decryption failed', 'error');
    }
}

function displayVisualization(steps) {
    const container = document.getElementById('visualizationContainer');
    const stepsContainer = document.getElementById('visualizationSteps');
    stepsContainer.innerHTML = '';
    container.style.display = 'block';

    steps.forEach((step, index) => {
        setTimeout(() => {
            const card = document.createElement('div');
            card.className = 'step-card';

            let dataHtml = '';
            if (step.data) {
                dataHtml = '<div class="step-data">';
                for (const [key, value] of Object.entries(step.data)) {
                    dataHtml += `
                        <div class="data-item">
                            <span class="data-label">${key}:</span>
                            <span class="data-value">${value}</span>
                        </div>`;
                }
                dataHtml += '</div>';
            }

            card.innerHTML = `
                <div class="step-header">
                    <div class="step-number">${step.step}</div>
                    <div class="step-title">${step.title}</div>
                </div>
                <div class="step-description">${step.description}</div>
                ${dataHtml}
            `;
            stepsContainer.appendChild(card);
        }, index * 250);
    });

    container.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ===== Hashing =====

async function computeHashes() {
    const text = document.getElementById('hashInput').value;
    if (!text) {
        showNotification('Enter text to hash', 'error');
        return;
    }
    try {
        const data = await postJSON('/api/hash', { text });
        if (!data.success) {
            showNotification(`Error: ${data.error}`, 'error');
            return;
        }
        let html = '<table><thead><tr><th>Algorithm</th><th>Digest</th></tr></thead><tbody>';
        for (const [algo, digest] of Object.entries(data.result)) {
            html += `<tr><td>${algo}</td><td>${digest}</td></tr>`;
        }
        html += '</tbody></table>';
        document.getElementById('hashResults').innerHTML = html;
        showNotification('Hashes computed', 'success');
    } catch (e) {
        showNotification('Hashing failed', 'error');
    }
}

async function identifyHash() {
    const value = document.getElementById('identifyInput').value;
    if (!value) {
        showNotification('Enter a hash to identify', 'error');
        return;
    }
    try {
        const data = await postJSON('/api/identify-hash', { value });
        const target = document.getElementById('identifyResults');
        if (!data.success) {
            target.innerHTML = `<p class="hint">Error: ${data.error}</p>`;
            return;
        }
        if (!data.candidates.length) {
            target.innerHTML = '<p class="hint">No matching hash format found.</p>';
            return;
        }
        target.innerHTML = `<p>Possible hash types: <strong>${data.candidates.join(', ')}</strong></p>`;
    } catch (e) {
        showNotification('Identification failed', 'error');
    }
}

// ===== CTF tools =====

async function autoSolve() {
    const text = document.getElementById('autoInput').value;
    if (!text) {
        showNotification('Enter text to analyze', 'error');
        return;
    }
    try {
        const data = await postJSON('/api/auto', { text });
        const target = document.getElementById('autoResults');
        if (!data.success) {
            target.innerHTML = `<p class="hint">Error: ${data.error}</p>`;
            return;
        }
        let html = '<h4 style="margin-top:15px;">Detector guesses</h4>';
        if (data.guesses.length) {
            html += '<table><thead><tr><th>Cipher</th><th>Confidence</th><th>Reason</th></tr></thead><tbody>';
            for (const g of data.guesses) {
                html += `<tr><td>${g.cipher}</td><td>${(g.confidence * 100).toFixed(0)}%</td><td>${g.reason}</td></tr>`;
            }
            html += '</tbody></table>';
        } else {
            html += '<p class="hint">No detector matches.</p>';
        }

        html += '<h4 style="margin-top:20px;">Candidate plaintexts</h4>';
        if (data.solutions.length) {
            html += '<table><thead><tr><th>Cipher</th><th>Key</th><th>Score</th><th>Plaintext</th></tr></thead><tbody>';
            for (const s of data.solutions) {
                const score = s.score !== null ? s.score.toFixed(1) : '∞';
                const pt = (s.plaintext || '(failed)').slice(0, 200);
                html += `<tr><td>${s.cipher}</td><td>${s.key ?? ''}</td><td>${score}</td><td>${escapeHTML(pt)}</td></tr>`;
            }
            html += '</tbody></table>';
        } else {
            html += '<p class="hint">No candidate solutions.</p>';
        }
        target.innerHTML = html;
        showNotification('Auto-solve complete', 'success');
    } catch (e) {
        showNotification('Auto-solve failed', 'error');
    }
}

async function bruteForce() {
    const cipher = document.getElementById('bruteCipher').value;
    const text = document.getElementById('bruteInput').value;
    if (!text) {
        showNotification('Enter ciphertext', 'error');
        return;
    }
    try {
        const data = await postJSON('/api/brute', { cipher, text, top: 10 });
        const target = document.getElementById('bruteResults');
        if (!data.success) {
            target.innerHTML = `<p class="hint">Error: ${data.error}</p>`;
            return;
        }
        let html = '<table><thead><tr><th>Key</th><th>Score</th><th>Plaintext</th></tr></thead><tbody>';
        for (const r of data.results) {
            html += `<tr><td>${r.key}</td><td>${r.score.toFixed(1)}</td><td>${escapeHTML(r.plaintext.slice(0, 200))}</td></tr>`;
        }
        html += '</tbody></table>';
        target.innerHTML = html;
        showNotification('Brute-force complete', 'success');
    } catch (e) {
        showNotification('Brute-force failed', 'error');
    }
}

async function frequencyAnalysis() {
    const text = document.getElementById('freqInput').value;
    if (!text) {
        showNotification('Enter text for analysis', 'error');
        return;
    }
    try {
        const data = await postJSON('/api/frequency', { text });
        if (!data.success) {
            showNotification(`Error: ${data.error}`, 'error');
            return;
        }
        const maxFreq = Math.max(...Object.values(data.observed), ...Object.values(data.english));
        let html = '<table><thead><tr><th>Letter</th><th>Observed %</th><th>English %</th><th>Visualization</th></tr></thead><tbody>';
        for (const letter of Object.keys(data.english)) {
            const obs = data.observed[letter] || 0;
            const eng = data.english[letter];
            const barWidth = maxFreq > 0 ? (obs / maxFreq * 200) : 0;
            html += `
                <tr>
                    <td>${letter}</td>
                    <td>${obs.toFixed(2)}</td>
                    <td>${eng.toFixed(2)}</td>
                    <td><span class="freq-bar" style="width:${barWidth}px;"></span></td>
                </tr>`;
        }
        html += '</tbody></table>';
        document.getElementById('freqResults').innerHTML = html;
        showNotification('Frequency analysis complete', 'success');
    } catch (e) {
        showNotification('Analysis failed', 'error');
    }
}

function escapeHTML(s) {
    return String(s)
        .replaceAll('&', '&amp;')
        .replaceAll('<', '&lt;')
        .replaceAll('>', '&gt;')
        .replaceAll('"', '&quot;');
}
