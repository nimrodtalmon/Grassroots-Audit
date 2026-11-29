#!/usr/bin/env node
// CSSN (19) review. Run with Node 18 or later.
// node papers/cssn-19-controls.mjs /path/to/GLP
// Reads the published schema term. The controls evaluate bounded schema traces;
// they do not implement the scheduler, the compiler, the UI or the Calculus.
// Each take assumes the guards will the act. Check preconditions in the source
// state and apply the matching additions and deletions simultaneously.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { createHash } from 'node:crypto';

function check(terms) {
  const tokens=terms.match(/'(?:[^']*)'|[A-Za-z_][A-Za-z_0-9]*|[\[\](),]/g);
  let pos=0;
  function list(end) {
    const xs=[];
    if(tokens[pos]!==end) {
      xs.push(parse());
      while(tokens[pos]===','){pos++;xs.push(parse());}
    }
    if(tokens[pos++]!==end)throw Error('bad delimiter');
    return xs;
  }
  function parse() {
    const s=tokens[pos++];
    if(s==='[')return list(']');
    if(tokens[pos]==='('){pos++;return {name:s,args:list(')')};}
    return s.replace(/^'|'$/g,'');
  }
  const [reflexive, schemas]=parse().args;
  const acts=Object.fromEntries(schemas.map(s=>[s.args[0],s.args]));
  const store=new Map();
  const key=a=>JSON.stringify(a);
  const subst=(x,e)=>typeof x==='string'?(e[x]??x):subst(x.args[0],e);
  function atom(a,e){return [a.args[0],...a.args[1].map(x=>subst(x,e))];}
  function bindings(a,e,names=[]) {
    const pat=atom(a,e),out=[];
    for(const f of store.values()){
      if(f.length!==pat.length)continue;
      const add={};
      if(pat.every((v,i)=>{if(v==='_')return true;
        if(names.includes(v)){if(v in add)return add[v]===f[i];add[v]=f[i];return true;}
        return v===f[i];}))out.push(add);
    }return out;
  }
  function expand(c,e) {
    const [ns,body,cond,each]=c.args;
    return bindings(body,e,ns).map(b=>({...e,...b})).filter(t=>holds(cond,t)).map(env=>[each,env]);
  }
  function holds(c,e){
    if(c==='true')return true;
    if(Array.isArray(c))return c.every(x=>holds(x,e));
    if(c.name==='atom'){const [pred,h,v]=atom(c,e);return (reflexive.includes(pred)&&h===v)||bindings(c,e).length>0;}
    if(c.name==='not')return !holds(c.args[0],e);
    if(c.name==='and')return c.args.every(x=>holds(x,e));
    if(c.name==='ne')return subst(c.args[0],e)!==subst(c.args[1],e);
    if(c.name==='forall')return expand(c,e).every(([x,b])=>holds(x,b));
    throw Error('unsupported condition '+c.name);
  }
  function changes(c,e,out){
    if(Array.isArray(c)){c.forEach(x=>changes(x,e,out));return;}
    if(c.name==='forall'){expand(c,e).forEach(([x,b])=>changes(x,b,out));return;}
    if(c.name==='atom'){out.push([true,atom(c,e)]);return;}
    if(c.name==='not'){
      const pat=atom(c.args[0],e);
      for(const f of store.values())if(f.length===pat.length&&f.every((v,i)=>pat[i]==='_'||v===pat[i]))out.push([false,f]);
      return;
    }
    throw Error('unsupported effect '+c.name);
  }
  const enabled=(n,e)=>holds(acts[n][4],e)&&holds(acts[n][5],e);
  function take(n,e){
    if(!enabled(n,e))throw Error(n+' disabled '+JSON.stringify(e));
    const out=[];changes(acts[n][3],e,out);
    for(const [add,f] of out){if(add)store.set(key(f),f);else store.delete(key(f));}
  }
  function need(ok,what){if(!ok)throw Error(what);}
  const has=(...f)=>store.has(key(f)), result={schema_count:schemas.length,reflexive};
  take('establish',{Alice:'alice'});take('enter',{Alice:'alice',Wendy:'wendy'});
  need(has('friend','alice','wendy')&&!has('friend','alice','alice'),'Enter');
  result.creator_becomes_friend_without_self_friendship=true;
  take('establish',{Alice:'bob'});
  take('acquaint',{Alice:'alice',Bob:'bob'});take('befriend',{Alice:'alice',Bob:'bob'});
  take('child_acquaint',{Alice:'alice',Bob:'bob',Wendy:'wendy'});
  take('child_befriend',{Alice:'alice',Bob:'bob',Wendy:'wendy'});
  const pre={Decider:'alice',Bob:'bob',Wendy:'wendy'};
  need(enabled('make_parent',pre),'make parent');
  const old=acts.make_parent[3].map(x=>atom(x,pre)).filter(f=>has(...f));
  need(old.length===4,'four old effects');result.make_parent_repeats=old;
  const end={Wendy:'wendy',Bob:'bob',Alice:'alice'};
  need(enabled('child_unfriend',end),'child unfriend');
  const del=[];changes(acts.child_unfriend[3],end,del);
  need(del.length===2,'no memberships');result.unfriend_without_groups=del.map(x=>x[1]);
  const single=[...store.entries()];
  take('make_parent',pre);
  take('resign',{Bob:'alice',Wendy:'wendy'});
  need(enabled('of_age',{Wendy:'wendy',Alice:'alice',Bob:'bob'}),'positive of age');
  store.clear();single.forEach(([k,v])=>store.set(k,v));
  take('resign',{Bob:'alice',Wendy:'wendy'});
  need(![...store.values()].some(f=>f[0]==='has_parent'&&f[1]==='wendy'),'last parent remains');
  need(!['alice','bob','wendy'].some(b=>enabled('of_age',{Wendy:'wendy',Alice:'alice',Bob:b})),'of age enabled');
  result.of_age_after_creator_resigns={another_parent:true,no_parent:false};
  store.clear();single.forEach(([k,v])=>store.set(k,v));
  take('child_create',{Wendy:'wendy',Alice:'alice',Grupo:'g'});
  take('child_post_own',{Wendy:'wendy',G1:'alice',Grupo:'g',Text:'hello'});
  take('enter',{Alice:'alice',Wendy:'will'});
  take('children_acquaint',{Wendy:'wendy',Will:'will',Alice:'alice',Bob:'alice'});
  take('children_of_one_parent_befriend',{Wendy:'wendy',Will:'will',Alice:'alice'});
  need(!has('friend','alice','alice'),'self friendship');
  result.common_parent_friendship_needs_no_self_friendship=true;
  take('children_of_one_parent_join',{Wendy:'wendy',Will:'will',Alice:'alice',Grupo:'g'});
  take('retire',{Wendy:'wendy',Decider:'alice'});
  need(has('member','will','g','wendy')&&has('listed','wendy','will','g'),'another member');
  result.other_child_remains_in_retired_leaders_group=true;
  const peer={Alice:'wendy',Bob:'wendy',Carol:'will',Text:'hello',Grupo:'g'};
  need(enabled('deliver',peer),'delivery to another member');
  take('deliver',peer);
  need(has('group_message','will','wendy','hello','g','wendy'),'peer did not receive post');
  result.pending_post_reaches_another_child_after_retirement=true;
  const deliver={Alice:'wendy',Bob:'wendy',Grupo:'g',Text:'hello'};
  need(has('retired','wendy')&&has('leader','wendy','g')&&!has('member','wendy','g','wendy')&&enabled('deliver_leader',deliver),'post retirement');
  take('deliver_leader',deliver);
  need(has('group_message','wendy','wendy','hello','g','wendy'),'no delivery');
  result.retired_leader_receives_own_pending_post=true;
  return result;
}

const root = process.argv[2];
if (!root) throw Error('Pass the path to a checkout of EShapiro2/GLP.');
const term = readFileSync(join(root, 'calculus/contracts/Children/term.glp.txt'));
const gitBlob = createHash('sha1').update('blob ' + term.length + '\0').update(term).digest('hex');
if (gitBlob !== 'eda6d4db3ac950837e915d322580a139e2b2f811') {
  throw Error('The schema term differs from the revision reviewed: ' + gitBlob);
}
const app = readFileSync(join(root, 'programs/cssn/Children.glp'), 'utf8');
const expression = term.toString().trim().replace(/\.$/, '');
if (!app.includes(expression)) throw Error('App and catalogue terms differ.');
console.log(JSON.stringify(check(expression), null, 2));
