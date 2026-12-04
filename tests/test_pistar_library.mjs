import assert from "node:assert/strict";
import {mergeLibrary,filterLibrary,totals} from "../web-cps/pistar-library.js";
const rows=Array.from({length:25000},(_,i)=>({protocol:["DMR","P25","NXDN"][i%3],network:"test",kind:"talkgroup",address:String(i+1),name:"TG "+(i+1)}));
const stored=mergeLibrary([],rows);assert.equal(stored.length,25000);assert.equal(mergeLibrary(stored,rows).length,25000);assert.equal(filterLibrary(stored,"DMR").length,8334);assert.equal(totals(stored).P25,8333);assert.equal(filterLibrary(stored,"","","25000").length,1);assert.equal(JSON.parse(JSON.stringify(stored)).length,25000);console.log("25,000 synthetic entries retained; no 1,024 limit");
