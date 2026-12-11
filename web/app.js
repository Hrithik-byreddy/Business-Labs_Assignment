let emailId;
let scopeId;

async function request(url, options) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.message || data.detail || "Request failed");
  return data;
}

async function ingest() {
  try {
    const limit = document.querySelector("#kbLimit").value;
    const data = await request(`http://127.0.0.1:8001/api/knowledge/ingest?limit=${limit}`, { method: "POST" });
    document.querySelector("#kbOutput").textContent = JSON.stringify(data, null, 2);
  } catch (error) { document.querySelector("#kbOutput").textContent = error.message; }
}

async function answer() {
  try {
    const question = document.querySelector("#question").value;
    const data = await request("http://127.0.0.1:8001/api/knowledge/answer", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, max_results: 5 })
    });
    document.querySelector("#kbOutput").textContent = JSON.stringify(data, null, 2);
  } catch (error) { document.querySelector("#kbOutput").textContent = error.message; }
}

async function draftEmail() {
  try {
    const data = await request("http://127.0.0.1:8002/api/emails/draft", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        id: "",
        subject: document.querySelector("#emailSubject").value,
        body: document.querySelector("#emailBody").value
      })
    });
    emailId = data.id;
    document.querySelector("#emailOutput").textContent = JSON.stringify(data, null, 2);
  } catch (error) { document.querySelector("#emailOutput").textContent = error.message; }
}

async function approveEmail() {
  if (!emailId) return;
  try {
    const data = await request(`http://127.0.0.1:8002/api/emails/${emailId}/approve`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: "{}"
    });
    document.querySelector("#emailOutput").textContent = JSON.stringify(data, null, 2);
  } catch (error) { document.querySelector("#emailOutput").textContent = error.message; }
}

async function analyzeMeeting() {
  try {
    const data = await request("http://127.0.0.1:8003/api/meetings/analyze", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ transcript: document.querySelector("#transcript").value })
    });
    scopeId = data.id;
    document.querySelector("#scopeOutput").textContent = JSON.stringify(data, null, 2);
  } catch (error) { document.querySelector("#scopeOutput").textContent = error.message; }
}

async function approveMeeting() {
  if (!scopeId) return;
  try {
    const data = await request(`http://127.0.0.1:8003/api/meetings/${scopeId}/approve`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ approved: true })
    });
    document.querySelector("#scopeOutput").textContent = JSON.stringify(data, null, 2);
  } catch (error) { document.querySelector("#scopeOutput").textContent = error.message; }
}
