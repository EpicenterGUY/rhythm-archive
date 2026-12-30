const {batch}=require('../tools/windows-v126.cjs'),assert=require('node:assert/strict');
for(const game of ['sdvx','chuni','maimai','taiko']){
 const row={key:'fixture',level:'15',count:5},a={game,rows:[row]};
 const d={...row,game,source:'synthetic',durationMs:11000,events:[[0,'a'],[999,'b'],[999,'a'],[1000,'a'],[10999,'b']]};
 const [r]=batch(a,[d]);
 assert.equal(r.peak1s,3);assert.equal(r.topShare,.8);assert.equal(r.simultaneousGroups,1);
 assert.equal(r.typeChangeRate,1);assert.equal(r.groupCount,4);
 assert.throws(()=>batch(a,[d,d]));
 for(const invalid of [{game:'bad'},{count:0},{source:''},{durationMs:10999},{events:d.events.slice().reverse()},{level:'14'}])assert.throws(()=>batch(a,[{...d,...invalid}]));
 assert.throws(()=>batch({...a,rows:[{...row,removed:true}]},[d]))
}
console.log('4 games passed')
