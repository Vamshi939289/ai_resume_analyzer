(function () {
  const zone = document.getElementById("dropzone"), input = document.getElementById("file-input");
  const form = document.getElementById("upload-form"), btn = document.getElementById("submit-btn");
  const bar = document.getElementById("progress"), wrap = document.getElementById("progress-wrap");
  const status = document.getElementById("status"), fname = document.getElementById("filename");

  function setFile(f) {
    if (!f) return;
    if (!f.name.toLowerCase().endsWith(".pdf")) { status.className = "small mt-2 text-danger"; status.textContent = "Only PDF files are allowed."; return; }
    if (f.size > 5 * 1024 * 1024) { status.className = "small mt-2 text-danger"; status.textContent = "File exceeds 5 MB."; return; }
    const dt = new DataTransfer(); dt.items.add(f); input.files = dt.files;
    fname.textContent = f.name; status.textContent = ""; btn.disabled = false;
  }
  zone.addEventListener("click", () => input.click());
  input.addEventListener("change", () => setFile(input.files[0]));
  ["dragover", "dragenter"].forEach(e => zone.addEventListener(e, ev => { ev.preventDefault(); zone.classList.add("bg-light"); }));
  ["dragleave", "drop"].forEach(e => zone.addEventListener(e, ev => { ev.preventDefault(); zone.classList.remove("bg-light"); }));
  zone.addEventListener("drop", ev => setFile(ev.dataTransfer.files[0]));

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    const xhr = new XMLHttpRequest();
    xhr.open("POST", form.action || window.location.href);
    xhr.setRequestHeader("X-Requested-With", "XMLHttpRequest");
    wrap.classList.remove("d-none"); btn.disabled = true; status.className = "small mt-2 text-muted";
    xhr.upload.onprogress = e => { if (e.lengthComputable) { bar.style.width = (e.loaded / e.total * 80) + "%"; status.textContent = "Uploading..."; } };
    xhr.upload.onload = () => { bar.style.width = "90%"; status.textContent = "Analyzing resume with NLP..."; };
    xhr.onload = function () {
      let data = {}; try { data = JSON.parse(xhr.responseText); } catch (e) {}
      if (data.ok) { bar.style.width = "100%"; window.location = data.redirect; }
      else { bar.classList.add("bg-danger"); status.className = "small mt-2 text-danger"; status.textContent = data.error || "Upload failed."; btn.disabled = false; }
    };
    xhr.onerror = () => { status.className = "small mt-2 text-danger"; status.textContent = "Network error."; btn.disabled = false; };
    xhr.send(new FormData(form));
  });
})();
