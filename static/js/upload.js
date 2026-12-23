document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("convert-form");
  if (!form) return;
  const input = document.getElementById("file-input");
  const list = document.getElementById("file-list");
  const result = document.getElementById("result");
  const drop = document.getElementById("dropzone");
  const submit = form.querySelector("button[type=submit]");
  let downloadUrl = null;
  const mb = bytes => `${(bytes/1024/1024).toFixed(2)} MB`;
  function responseFilename(disposition) {
    const extended = /filename\*=UTF-8''([^;]+)/i.exec(disposition || "");
    if (extended) {
      try { return decodeURIComponent(extended[1].replace(/^"|"$/g, "")); } catch (_) {}
    }
    const basic = /filename="?([^";]+)"?/i.exec(disposition || "");
    return basic ? basic[1] : "convertx-output";
  }
  window.addEventListener("pagehide", () => {
    if (downloadUrl) URL.revokeObjectURL(downloadUrl);
  });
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
      const contentType=response.headers.get("Content-Type")||"";
      if(!response.ok) {
        const data=contentType.includes("application/json") ? await response.json() : null;
        throw new Error((data&&(data.error||data.detail))||`Processing failed (HTTP ${response.status}).`);
      }
      if(contentType.includes("application/json")) {
        const data=await response.json();
        throw new Error(data.error||data.detail||"The server did not return a converted file.");
      }
      const blob=await response.blob();
      if(downloadUrl) URL.revokeObjectURL(downloadUrl);
      downloadUrl=URL.createObjectURL(blob);
      const outputName=responseFilename(response.headers.get("Content-Disposition"));
      result.className="result-panel success";
      const originalSize=Number(response.headers.get("X-ConvertX-Original-Size"));
      const outputSize=Number(response.headers.get("X-ConvertX-Output-Size"));
      const savedSize=Number(response.headers.get("X-ConvertX-Saved-Size"));
      const compression=response.headers.get("X-ConvertX-Compression-Percentage")||"0";
      const heading=document.createElement("strong");
      heading.textContent="Conversion completed!";
      result.replaceChildren(heading,document.createElement("br"),document.createTextNode(outputName));
      if(Number.isFinite(originalSize)&&Number.isFinite(outputSize)&&Number.isFinite(savedSize)){
        const stats=document.createElement("div");
        stats.className="conversion-stats";
        stats.textContent=`Original: ${mb(originalSize)} · Output: ${mb(outputSize)} · Saved: ${mb(savedSize)} (${compression}%)`;
        result.appendChild(stats);
      }
      const targetMessage=response.headers.get("X-ConvertX-Target-Message");
      if(targetMessage){
        const target=document.createElement("div");
        target.className="target-message";
        target.textContent=targetMessage;
        result.appendChild(target);
      }
      const lineBreak=document.createElement("br");
      const link=document.createElement("a");
      link.className="download-link";
      link.href=downloadUrl;
      link.download=outputName;
      link.textContent="Download converted file →";
      result.append(lineBreak,link);
    } catch(err) {
      result.className="result-panel error"; result.textContent=err.message;
    } finally {
      submit.disabled=false; submit.textContent="Convert file";
    }
  });
});
