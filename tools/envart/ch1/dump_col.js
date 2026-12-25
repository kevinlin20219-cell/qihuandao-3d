// 物理世界里所有固定碰撞体（按类型）
const out={boxes:[],cyl:[],tri:[]}; let n=0; Q.ph.world.forEachCollider(c=>{ n++; const s=c.shape,t=c.translation(),r=c.rotation(); const ty=s.type;
 if(ty===1) out.boxes.push([t.x,t.y,t.z,s.halfExtents.x,s.halfExtents.y,s.halfExtents.z,r.x,r.y,r.z,r.w,c.parent()?1:0]);
 else if(ty===10) out.cyl.push([t.x,t.y,t.z,s.radius,s.halfHeight]); else if(s.vertices&&s.indices) out.tri.push([s.vertices.length/3,s.indices.length/3]); else out['t'+ty]=(out['t'+ty]||0)+1; }); out.n=n; return out;
