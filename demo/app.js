const get = id => document.getElementById(id);
const input = get("source"), result = get("result");
async function start() {
  const [words, phrases] = await Promise.all(["words", "phrases"].map(async name => {
    const response = await fetch("../skills/persian-diacritization/scripts/" + name + ".json");
    if (!response.ok) throw Error();
    return response.json();
  }));
  function render() {
    const parts = input.value.split(/([\s،.؟!]+)/u);
    for (let i = 0; i < parts.length; i += 2) {
      for (let n = 7; n >= 1; n -= 2) {
        if (i + n > parts.length) continue;
        const key = parts.slice(i, i + n).join("");
        const dict = n === 1 ? words : phrases;
        if (Object.hasOwn(dict, key)) {
          parts.splice(i, n, dict[key]);
          break;
        }
      }
    }
    result.textContent = parts.join("");
    get("status").textContent = "";
  }
  input.oninput = render;
  for (const sample of ["قیمت محصولات", "در خانه را ببند", "بارتون رو تحویل گرفتید؟"]) {
    const button = document.createElement("button");
    button.textContent = sample;
    button.onclick = () => { input.value = sample; render(); };
    get("choices").append(button, " ");
  }
  get("copy").disabled = false;
  get("copy").onclick = async () => {
    try {
      await navigator.clipboard.writeText(result.textContent);
      get("status").textContent = "کپی شد";
    } catch { get("status").textContent = "متن خروجی را انتخاب و کپی کنید."; }
  };
  render();
}
start().catch(() => { get("status").textContent = "برای بارگذاری فرهنگ، دمو را از سرور محلی باز کنید."; });
