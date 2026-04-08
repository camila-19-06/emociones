function updateMetrics() {
    fetch('/data')
        .then(response => response.json())
        .then(data => {
            document.getElementById('emotion-val').innerText = data.emotion;
            document.getElementById('gender-val').innerText = data.gender;
            document.getElementById('age-num').innerText = data.age;
            
            
            const dot = document.querySelector('.dot');
            if (data.emotion !== "Esperando...") {
                dot.style.background = "#10b981";
            } else {
                dot.style.background = "#64748b";
            }
        })
        .catch(err => {
            console.error("Error fetching biometric data:", err);
            document.getElementById('status-text').innerText = "Reconectando con IA...";
            document.getElementById('status-text').style.color = "#ef4444";
        });
}


setInterval(updateMetrics, 1000);
updateMetrics();
