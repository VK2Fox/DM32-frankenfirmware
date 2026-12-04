import assert from "node:assert/strict";
import {mergeLibrary,filterLibrary,totals} from "../web-cps/pistar-library.js";
const rows=Array.from({length:25000},(_,i)=>({protocol:["DMR","P25","NXDN"][i%3],network:"test",kind:"talkgroup",address:String(i+1),name:"TG "+(i+1)}));
const stored=mergeLibrary([],rows);assert.equal(stored.length,25000);assert.equal(mergeLibrary(stored,rows).length,25000);assert.equal(filterLibrary(stored,"DMR").length,8334);assert.equal(totals(stored).P25,8333);assert.equal(filterLibrary(stored,"","","25000").length,1);assert.equal(JSON.parse(JSON.stringify(stored)).length,25000);console.log("25,000 synthetic entries retained; no 1,024 limit");

import {mergeExpanded} from "../web-cps/pistar-library.js";
const result=mergeExpanded([],rows);assert.equal(result.rows.length,20000);assert.equal(result.overflow,5000);assert.equal(result.rows[1024].number,1025);assert.equal(result.rows[19999].number,20000);assert.equal(mergeExpanded(result.rows,rows.slice(0,20000)).added,0);assert.equal(mergeExpanded([], [{protocol:"DMR",kind:"talkgroup",address:"9",name:"a"},{protocol:"P25",kind:"talkgroup",address:"9",name:"b"}]).rows.length,2);console.log("Expanded codeplug: 20,000 contacts, unique slots, overflow and mode separation verified");
