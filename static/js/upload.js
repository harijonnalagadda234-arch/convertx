document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("convert-form");
  if (!form) return;
  const input = document.getElementById("file-input");
  const list = document.getElementById("file-list");
  const result = document.getElementById("result");
  const drop = document.getElementById("dropzone");
  const submit = form.querySelector("button[type=submit]");
  function showFiles() {
    list.textContent = Array.from(input.files).map(f => `${f.name} (${(f.size/1024/1024).toFixed(2)} MB)`).join(" · ");
  }
  input.addEventListener("change", showFiles);
  ["dragenter","dragover"].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.add("dragging");}));
  ["dragleave","drop"].forEach(e=>drop.addEventListener(e,ev=>{ev.preventDefault();drop.classList.remove("dragging");}));
  drop.addEventListener("drop",ev=>{input.files=ev.dataTransfer.files;showFiles();});
  form.addEventListener("submit", async ev => {
    ev.preventDefault();
    if (!input.files.length) return;
    submit.disabled=true; submit.textContent="Processing…";
    result.hidden=false; result.className="result-panel processing"; result.textContent="Your file is being processed. Please wait.";
    try {
      const response=await fetch(form.dataset.url,{method:"POST",body:new FormData(form),headers:{"X-Requested-With":"XMLHttpRequest"}});
      const data=await response.json();
      if(!response.ok) throw new Error(data.error||data.detail||"Processing failed.");
      if(data.status==="failed") throw new Error(data.error||"Processing failed.");
      result.className="result-panel success";
      const mb = bytes => `${(bytes/1024/1024).toFixed(2)} MB`;
      let stats="";
      if(typeof data.original_size==="number"){
        stats=`<div class="conversion-stats"><span>Original: ${mb(data.original_size)}</span><span>Output: ${mb(data.output_size)}</span><span>Saved: ${mb(data.saved_size)} (${data.compression_percentage}%)</span></div>`;
      }
      const target=data.target_message ? `<div class="target-message">${escapeHtml(data.target_message)}</div>` : "";
      result.innerHTML=`<strong>Conversion completed!</strong><br><span>${escapeHtml(data.output_name)}</span>${stats}${target}<br><a class="download-link" href="${data.download_url}">Download converted file →</a>`;
    } catch(err) {
      result.className="result-panel error"; result.textContent=err.message;
    } finally {
      submit.disabled=false; submit.textContent="Convert file";
    }
  });
  function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
});
