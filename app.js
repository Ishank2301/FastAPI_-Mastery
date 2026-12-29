const get = id => document.getElementById(id);
let latest = 0;
async function run() {
  const name = get("path").value;
  const id = ++latest;
  get("request").textContent = "GET " + get("path").selectedOptions[0].textContent.split(" ")[0];
  get("status").textContent = "Loading…";
  get("body").textContent = "";
  try {
    const response = await fetch("./examples/" + name + ".json");
    if (!response.ok) throw Error();
    const data = await response.json();
    if (id !== latest) return;
    get("status").textContent = "HTTP " + data.status;
    get("body").textContent = JSON.stringify(data.body,null,2);
  } catch {
    if (id === latest) get("status").textContent = "Could not fetch the example. Try again.";
  }
}
get("run").onclick = run;
get("path").onchange = run;
run();
