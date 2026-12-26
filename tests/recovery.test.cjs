const {strict:assert}=require('assert'),vm=require('vm'),fs=require('fs');
const src=fs.readFileSync('index.html','utf8');
const code=src.slice(src.indexOf(' // Live 1.2: password recovery'),src.indexOf(' async function connect(){'));
const canonical='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/';
function harness(hash=''){
 const ids={},calls=[];function field(){return {value:'',hidden:false,required:false,disabled:false,validity:{valid:true},previousElementSibling:{},addEventListener(){}}}
 for(const n of ['Email','Password','Confirm','Submit','Close','Status','Form','Forgot','Url','Key'])ids[n]=field();
 const dial={open:false,style:{},setAttribute(){},addEventListener(){},showModal(){this.open=true},close(){this.open=false},querySelector(id){return ids[id.replace('#pcRecovery','')]}};
 const config={url:'https://test.supabase.co',key:'sb_publishable_test'};ids.Url.value=config.url;ids.Key.value=config.key;ids.Email.value='team@example.test';
 const ctx={URL,URLSearchParams,location:new URL(canonical+hash),history:{replaceState(s,t,url){ctx.location=new URL(url,canonical)}},document:{createElement(){return dial},body:{append(){}}},q:id=>ids[id],status:t=>calls.push(['status',t]),config,draftScope:config.url,authBusy:false,working:false,clearTimeout,setTimeout,check:r=>{if(r.error)throw Error(r.error.message);return r.data},client:{auth:{async resetPasswordForEmail(...a){calls.push(['request',...a]);return {}},async getUser(){return {data:{user:{id:'test'}}}},async updateUser(o){calls.push(['update',o.password.length]);return {}},async signOut(o){calls.push(['logout',o.scope]);return {data:{}}}}}};
 vm.createContext(ctx);vm.runInContext(code,ctx);return {ids,calls,dial,ctx,run:s=>vm.runInContext(s,ctx)};
}
(async()=>{
 let h=harness();h.ids.Forgot.onclick();assert(h.dial.open);assert.equal(h.ids.Email.value,'team@example.test');await h.ids.Form.onsubmit({preventDefault(){}});assert.equal(h.calls[0][0],'request');assert.equal(h.calls[0][2].redirectTo,canonical);assert.match(h.ids.Status.textContent,/Falls/);await h.ids.Close.onclick();assert(!h.dial.open);console.log('PASS request+canonical redirect+generic result');
 h=harness('#access_token=test&type=recovery');h.run("recoveryAccount='test';recoveryModeSet('reset');recoveryCleanURL()");assert.equal(h.ctx.location.hash,'');assert.equal(h.ids.Email.hidden,true);assert.equal(h.ids.Password.hidden,false);
 h.ids.Password.value='test-password-123';h.ids.Confirm.value='not-equal-123';await h.ids.Form.onsubmit({preventDefault(){}});assert.match(h.ids.Status.textContent,/identisch/);assert.equal(h.calls.length,0);
 h.ids.Confirm.value=h.ids.Password.value;await h.ids.Form.onsubmit({preventDefault(){}});assert.deepEqual(h.calls[0],['update',17]);assert.match(h.ids.Status.textContent,/Passwort gespeichert/);assert.equal(h.ids.Password.value,'');await h.ids.Close.onclick();assert.deepEqual(h.calls[1],['logout','local']);assert(!h.dial.open);console.log('PASS password mismatch, update, clean URL, logout');
 h=harness('#error=access_denied&error_code=otp_expired');h.run("recoveryFail('Link ungültig')");assert.equal(h.ids.Submit.hidden,true);assert.match(h.ids.Status.textContent,/ungültig/);assert.equal(h.ctx.location.hash,'');await h.ids.Close.onclick();assert(!h.dial.open);console.log('PASS expired recovery');
 h=harness();h.run("recoveryModeSet('reset')");h.ids.Password.value=h.ids.Confirm.value='test-password-123';await h.ids.Form.onsubmit({preventDefault(){}});assert.match(h.ids.Status.textContent,/nicht mehr gültig/);assert(!h.calls.length);console.log('PASS no validated recovery account: reject');
})().catch(e=>{console.error(e);process.exit(1)});
