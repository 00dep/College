// Marquee text repeat kore infinite loop er jonno
document.querySelectorAll(".track").forEach(t => {
  const word = t.dataset.text + "\u00A0\u00A0";
  t.textContent = word.repeat(16);
});

// Stats count-up (ekbar-i, scroll e dekhle)
const nums = document.querySelectorAll("[data-count]");
const io = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (!e.isIntersecting) return;
    const el = e.target, end = +el.dataset.count;
    let n = 0;
    const step = Math.max(1, Math.ceil(end / 30));
    const id = setInterval(() => {
      n = Math.min(end, n + step);
      el.textContent = n;
      if (n === end) clearInterval(id);
    }, 40);
    io.unobserve(el);
  });
}, { threshold: .6 });
nums.forEach(n => io.observe(n));

const countdown = document.querySelector("#countdown");
if (countdown) {
  const target = new Date(countdown.dataset.countdown).getTime();
  const updateCountdown = () => {
    const remaining = Math.max(0, target - Date.now());
    const totalSeconds = Math.floor(remaining / 1000);
    const values = {
      days: Math.floor(totalSeconds / 86400),
      hours: Math.floor((totalSeconds % 86400) / 3600),
      minutes: Math.floor((totalSeconds % 3600) / 60),
      seconds: totalSeconds % 60
    };

    Object.entries(values).forEach(([unit, value]) => {
      const element = countdown.querySelector(`[data-unit="${unit}"]`);
      if (element) element.textContent = String(value).padStart(unit === "days" ? 2 : 2, "0");
    });
  };

  updateCountdown();
  setInterval(updateCountdown, 1000);
}
