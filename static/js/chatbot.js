// Simple chatbot client for JanSetu

document.addEventListener('DOMContentLoaded', () => {
  const sendBtn = document.getElementById('chat-send-btn');
  const input = document.getElementById('chat-input');
  const messages = document.getElementById('chat-messages');

  function appendMessage(text, cls = 'user') {
    const el = document.createElement('div');
    el.className = `chat-message ${cls}`;
    el.textContent = text;
    messages.appendChild(el);
    messages.scrollTop = messages.scrollHeight;
  }

  async function sendMessage() {
    const message = input.value.trim();
    if (!message) return;
    appendMessage(message, 'user');
    input.value = '';

    appendMessage('Thinking...', 'assistant-loading');
    try {
      const res = await apiFetch('/api/complaints/chat/', {
        method: 'POST',
        body: JSON.stringify({ message })
      });
      // remove loading
      const loading = messages.querySelector('.assistant-loading');
      if (loading) loading.remove();

      appendMessage(res.reply || 'Sorry, no response from AI.', 'assistant');
    } catch (err) {
      const loading2 = messages.querySelector('.assistant-loading');
      if (loading2) loading2.remove();
      appendMessage('Error contacting chatbot. Try again later.', 'assistant');
      console.error('Chatbot error', err);
    }
  }

  if (sendBtn) sendBtn.addEventListener('click', sendMessage);
  if (input) input.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      sendMessage();
    }
  });
});
