#!/usr/bin/env node
// SoulInTime statement verifier, sit-statement/0.1. One file, Node 18+ built-ins only (WebCrypto Ed25519). Works offline.
//   node verify_statement.mjs statement.json [--file FILE | --hash SHA256] [--ots proof.ots]
// Checks shape, sha256 of your file (or the hash you pass), the Ed25519 signature over the RFC 8785 (JCS) canonical JSON of
// every field except sig against the published key, and with --ots the .ots digest; then prints the OpenTimestamps command.
import {readFileSync} from 'node:fs';
import {createHash,webcrypto} from 'node:crypto';
const KEYS={'0a64aa45b8ce17a7':'GrcQ1ZzlNQAtU8GyezaWCmyFjzjP2NEknvkAd5CQXxc'}; // also at https://soulintime.com/protocol#statements
const b64u=s=>Buffer.from(s.replace(/-/g,'+').replace(/_/g,'/'),'base64');
const jcs=v=>v===null?'null':typeof v==='string'?JSON.stringify(v):typeof v==='number'?(Number.isSafeInteger(v)?String(v):(()=>{throw Error('non-integer number')})()):typeof v==='boolean'?String(v):(typeof v==='object'&&!Array.isArray(v))?'{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+jcs(v[k])).join(',')+'}':(()=>{throw Error('unsupported value')})();
const HEX=/^[0-9a-f]{64}$/;

const ED_P=2n**255n-19n, ED_L=2n**252n+27742317777372353535851937790883648493n;
const edMod=(x,m=ED_P)=>((x%m)+m)%m;
function edPow(a,n,m=ED_P){let x=1n;a=edMod(a,m);while(n>0n){if(n&1n)x=x*a%m;a=a*a%m;n>>=1n;}return x;}
const ED_D=edMod(-121665n*edPow(121666n,ED_P-2n)),ED_I=edPow(2n,(ED_P-1n)/4n);
function edFromLE(bytes){let n=0n;for(let i=bytes.length-1;i>=0;i--)n=(n<<8n)+BigInt(bytes[i]);return n;}
function edRecoverX(y){const xx=edMod((y*y-1n)*edPow(edMod(ED_D*y*y+1n),ED_P-2n));let x=edPow(xx,(ED_P+3n)/8n);if(edMod(x*x-xx)!==0n)x=edMod(x*ED_I);if(edMod(x*x-xx)!==0n)throw Error('not an Ed25519 point');return x;}
function edDecode(bytes){if(bytes.length!==32)throw Error('bad Ed25519 point length');const sign=bytes[31]>>7;const y=edFromLE(bytes)&((1n<<255n)-1n);if(y>=ED_P)throw Error('non-canonical Ed25519 point');let x=edRecoverX(y);if(Number(x&1n)!==sign)x=edMod(-x);if(x===0n&&sign===1)throw Error('non-canonical Ed25519 sign');return [x,y,1n,edMod(x*y)];}
function edAdd(P,Q){const A=edMod((P[1]-P[0])*(Q[1]-Q[0])),B=edMod((P[1]+P[0])*(Q[1]+Q[0])),C=edMod(2n*P[3]*Q[3]*ED_D),D=edMod(2n*P[2]*Q[2]);const E=edMod(B-A),F=edMod(D-C),G=edMod(D+C),H=edMod(B+A);return [edMod(E*F),edMod(G*H),edMod(F*G),edMod(E*H)];}
function edMul(s,P){let Q=[0n,1n,1n,0n];while(s>0n){if(s&1n)Q=edAdd(Q,P);P=edAdd(P,P);s>>=1n;}return Q;}
function edEq(P,Q){return edMod(P[0]*Q[2]-Q[0]*P[2])===0n&&edMod(P[1]*Q[2]-Q[1]*P[2])===0n;}
function strictEd25519Points(pub,sig){try{if(pub.length!==32||sig.length!==64)return false;const A=edDecode(pub),R=edDecode(sig.subarray(0,32)),zero=[0n,1n,1n,0n];if(edEq(edMul(8n,A),zero)||!edEq(edMul(ED_L,A),zero))return false;if(edEq(edMul(8n,R),zero)||!edEq(edMul(ED_L,R),zero))return false;return edFromLE(sig.subarray(32))<ED_L;}catch{return false;}}

function shape(st){
 if(!st||typeof st!=='object'||Array.isArray(st))return 'not an object';
 const base=['v','sha256','status','block_height','block_hash','ots_sha256','issued_at','issuer','kid','sig'];
 const want=(st.status==='refused'?[...base,'reason']:st.priority===true?[...base,'priority']:base).sort();
 if(JSON.stringify(Object.keys(st).sort())!==JSON.stringify(want))return 'fields mismatch';
 if(st.v!=='sit-statement/0.1')return 'unknown version';
 if(typeof st.sha256!=='string'||!HEX.test(st.sha256)||typeof st.block_hash!=='string'||!HEX.test(st.block_hash))return 'bad hash/block';
 if(!Number.isSafeInteger(st.block_height)||st.block_height<=0)return 'bad block_height';
 if(st.status==='confirmed'&& (typeof st.ots_sha256!=='string'||!HEX.test(st.ots_sha256)))return 'confirmed needs ots_sha256';
 if(st.status==='refused'&&(st.ots_sha256!==null||!['not_found','not_confirmed'].includes(st.reason)))return 'bad refusal';
 if(!['confirmed','refused'].includes(st.status))return 'status must be confirmed or refused (pending is never a statement)';
 if(typeof st.issued_at!=='string'||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(st.issued_at))return 'bad issued_at format';
 const issued=new Date(st.issued_at);
 if(!Number.isFinite(issued.getTime())||issued.toISOString().replace('.000Z','Z')!==st.issued_at)return 'invalid UTC issued_at';
 if(typeof st.issuer!=='string'||!st.issuer.trim())return 'issuer must be a non-empty string';
 if(typeof st.kid!=='string'||!/^[0-9a-f]{16}$/.test(st.kid))return 'kid must be 16 lowercase hex';
 if(typeof st.sig!=='string'||!/^[A-Za-z0-9_-]{86}$/.test(st.sig))return 'sig must be 86 unpadded base64url characters';
 return null;
}
const args=process.argv.slice(2);const opt=n=>{const i=args.indexOf(n);return i>=0?args[i+1]:null};
let st=JSON.parse(readFileSync(args[0],'utf8'));if(st&&st.statement)st=st.statement;
let ok=true;const res=(c,m)=>{ok=ok&&c;console.log((c?'PASS ':'FAIL ')+m)};
const e=shape(st);res(!e,'shape sit-statement/0.1'+(e?': '+e:''));if(e)process.exit(1);
if(opt('--file')){const h=createHash('sha256').update(readFileSync(opt('--file'))).digest('hex');res(h===st.sha256,'sha256(file) = '+h)}
else if(opt('--hash'))res(opt('--hash').trim().toLowerCase()===st.sha256,'given hash equals statement sha256');
const keyPath=opt('--key');
const supplied=keyPath?JSON.parse(readFileSync(keyPath,'utf8')):null;
const keys=supplied?{[supplied.kid]:supplied.public_key_b64u}:KEYS;
const pk=keys[st.kid];res(!!pk,'key id '+st.kid+' is an available key');
if(pk){const raw=b64u(pk);res(createHash('sha256').update(raw).digest('hex').slice(0,16)===st.kid,'kid = first 16 hex of sha256(public key)');
 const signature=b64u(st.sig);
 const strictOk=strictEd25519Points(raw,signature);
 res(strictOk,'Ed25519 A/R are canonical non-small prime-order points and S < L');
 if(strictOk){const {sig,...body}=st;const key=await webcrypto.subtle.importKey('raw',raw,{name:'Ed25519'},false,['verify']);
 res(await webcrypto.subtle.verify({name:'Ed25519'},key,signature,new TextEncoder().encode(jcs(body))),'Ed25519 signature over JCS(all fields but sig)');}}
if(opt('--ots')){const ob=readFileSync(opt('--ots'));if(st.status==='confirmed')res(createHash('sha256').update(ob).digest('hex')===st.ots_sha256,'sha256(.ots) = ots_sha256');res(ob.length>=65&&ob.subarray(33,65).toString('hex')===st.sha256,'.ots commits to statement sha256');}
if(st.status==='confirmed'){console.log('Block check (OpenTimestamps):');console.log('  ots verify -d '+st.sha256+' '+(opt('--ots')||'proof.ots'));console.log('  expected: block '+st.block_height+', whose hash on any explorer is '+st.block_hash);}
else console.log('Signed refusal: not confirmed ('+st.reason+') as of block '+st.block_height+'. Do not cite a block.');
console.log('RESULT: '+(ok?'all checks passed':'FAILED'));process.exit(ok?0:1);
