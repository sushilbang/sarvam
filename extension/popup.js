document.getElementById('process-btn').addEventListener('click', async () => {
  const outputDiv = document.getElementById('output');
  const audioPlayer = document.getElementById('audio-player');
  const btn = document.getElementById('process-btn');
  
  btn.disabled = true;
  outputDiv.innerText = "Extracting clean content and translating...";
  audioPlayer.style.display = 'none';

  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  
  chrome.scripting.executeScript({
    target: { tabId: tab.id },
    func: () => {
      // 1. Check if the page has an explicit article or main content body wrapper
      let contentRoot = document.querySelector('article') || document.querySelector('main') || document.body;
      
      // 2. Clone it to prevent messing up the real webpage display
      let clone = contentRoot.cloneNode(true);
      
      // 3. Purge standard layout noise selectors completely
      const noiseSelectors = 'nav, header, footer, script, style, noscript, button, input, iframe, .sidebar, .comments, .advertisement, [role="banner"], [role="navigation"]';
      clone.querySelectorAll(noiseSelectors).forEach(el => el.remove());
      
      // 4. Gather only specific textual elements to retain narrative context
      const textNodes = clone.querySelectorAll('h1, h2, h3, p');
      let cleanLines = [];
      
      textNodes.forEach(node => {
        let txt = node.innerText.trim();
        // Skip empty blocks or isolated single/double words (like "Share", "More", etc.)
        if (txt.length > 10) { 
          cleanLines.push(txt);
        }
      });
      
      // Join cleanly with spaces to form structured paragraphs
      return cleanLines.join("\n\n");
    }
  }, async (results) => {
    if (!results || !results[0] || !results[0].result) {
      outputDiv.innerText = "Error: Could not find clean article text.";
      btn.disabled = false;
      return;
    }

    const cleanText = results[0].result;

    try {
      const response = await fetch('http://127.0.0.1:5000/process-text', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: cleanText })
      });

      const data = await response.json();

      if (data.error) {
        outputDiv.innerText = "Error: " + data.error;
      } else {
        outputDiv.innerText = data.translated_text;
        if (data.audio) {
          audioPlayer.src = `data:audio/wav;base64,${data.audio}`;
          audioPlayer.style.display = 'block';
          audioPlayer.play();
        }
      }
    } catch (err) {
      outputDiv.innerText = "Connection failed to Python backend.";
      console.error(err);
    } finally {
      btn.disabled = false;
    }
  });
});