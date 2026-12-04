import pathlib,sys
root=pathlib.Path(sys.argv[1])
project=pathlib.Path(__file__).resolve().parents[1]
p=root/"static/js/report.js"
p.write_text((project/"web-suite/vk-report.js").read_text())
p=root/"static/js/flasher/app.js"
s=p.read_text()
def replace(old,new):
 global s
 if s.count(old)!=1:raise RuntimeError("Reporting overlay marker mismatch: "+old)
 s=s.replace(old,new,1)
replace('const FLASH_LOG = new URLSearchParams(location.search).get("reporting") !== "0";','const FLASH_LOG = false;')
replace('function analysisOffer(cand, boardId, problem = null) {','''function analysisOffer(cand, boardId, problem = null) {
 return cand && !S.sim ? h("div",{class:"notice"},h("p",{},"Firmware analysis reports go to VK2FOX GitHub. No firmware sample is uploaded."),reportButton()) : null;
}
function upstreamAnalysisOfferUnused(cand, boardId, problem = null) {''')
# Fail closed for all remaining upstream API calls, including old build paths and telemetry.
replace('const API = "https://api.radiofoundry.org/v1/";','const API = new URL("/api/upstream-disabled/",location.origin).href;')
p.write_text(s)
