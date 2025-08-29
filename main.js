// main.js
document.addEventListener("DOMContentLoaded", () => {
  const joinBtn = document.getElementById("joinBtn");
  const joinModal = document.getElementById("joinModal");
  const closeModal = document.getElementById("closeModal");
  const cancelBtn = document.getElementById("cancelBtn");
  const joinForm = document.getElementById("joinForm");
  const ctaEvents = document.getElementById("ctaEvents");
  const ctaResources = document.getElementById("ctaResources");

  function openModal(){
    joinModal.setAttribute("aria-hidden", "false");
    // track open event
    navigator.sendBeacon && navigator.sendBeacon("/api/track", JSON.stringify({action:"open_join_modal"}));
  }
  function closeModalFunc(){
    joinModal.setAttribute("aria-hidden", "true");
  }

  joinBtn && joinBtn.addEventListener("click", openModal);
  closeModal && closeModal.addEventListener("click", closeModalFunc);
  cancelBtn && cancelBtn.addEventListener("click", closeModalFunc);

  // smooth scroll CTAs
  ctaEvents && ctaEvents.addEventListener("click", () => {
    document.getElementById("events").scrollIntoView({behavior:"smooth"});
    fetch("/api/track", {method:"POST", headers:{'Content-Type':'application/json'}, body: JSON.stringify({action:"click_cta_events"})});
  });
  ctaResources && ctaResources.addEventListener("click", () => {
    document.getElementById("resources").scrollIntoView({behavior:"smooth"});
    fetch("/api/track", {method:"POST", headers:{'Content-Type':'application/json'}, body: JSON.stringify({action:"click_cta_resources"})});
  });

  // Join form submission via fetch
  joinForm && joinForm.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const fd = new FormData(joinForm);
    const payload = {
      name: fd.get("name"),
      email: fd.get("email"),
      interests: fd.get("interests")
    };
    try {
      const resp = await fetch("/api/join", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(payload)
      });
      if (resp.ok) {
        alert("Thanks! You've been added to the club list.");
        joinForm.reset();
        closeModalFunc();
      } else {
        alert("Server error, try again.");
      }
    } catch (err) {
      alert("Network error.");
    }
  });

  // track basic interactions (click anywhere to test)
  document.addEventListener("click", (e) => {
    const tag = e.target.tagName.toLowerCase();
    const text = e.target.innerText || "";
    // lightweight event send
    navigator.sendBeacon && navigator.sendBeacon("/api/track", JSON.stringify({action:"click", tag, text}));
  });
});
