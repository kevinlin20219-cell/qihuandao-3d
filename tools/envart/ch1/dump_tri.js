const enc=(a)=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(s)};
const L=[];Q.ph.world.forEachCollider(c=>{const s=c.shape;if(s.vertices&&s.indices)L.push([enc(Float32Array.from(s.vertices)),enc(Uint32Array.from(s.indices))])});return L;
