const growth = document.getElementById("growthRange");
const days = document.getElementById("daysRange");
const growthValue = document.getElementById("growthValue");
const daysValue = document.getElementById("daysValue");
const result = document.getElementById("simulationResult");
const run = document.getElementById("runSimulation");
function syncLabels(){ growthValue.textContent = growth.value + "%"; daysValue.textContent = days.value + " days"; }
growth.addEventListener("input",syncLabels); days.addEventListener("input",syncLabels);
run.addEventListener("click", async () => {
  run.disabled = true; run.textContent = "Calculating...";
  try {
    const response = await fetch("/api/simulate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({growth:growth.value,days:days.value})});
    const data = await response.json();
    const risky = data.results.filter(x=>["Critical","High"].includes(x.risk));
    result.innerHTML = `<b>Scenario complete.</b><br>${data.growth}% demand increase over ${data.days} days. ${risky.length} facility-medicine combinations are at high or critical stockout risk under this scenario.` +
      (risky.length ? `<ul>${risky.slice(0,5).map(x=>`<li>${x.medicine} at ${x.facility}: ${x.days_left} days remaining (${x.risk})</li>`).join("")}</ul>` : "<br>No high or critical stockout signals under these assumptions.");
  } catch(e) { result.textContent = "Could not run the simulation. Check that the Flask server is running."; }
  finally { run.disabled = false; run.innerHTML = 'Run scenario <span>↗</span>'; }
});
syncLabels();
