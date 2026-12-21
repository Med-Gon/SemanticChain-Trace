// Independent verification of SemanticChain-Trace credentials with the
// Digital Bazaar reference libraries (eddsa-jcs-2022 cryptosuite).
// Usage: node verify.mjs <vcs.json>   (JSON array of {label, vc})
import fs from 'node:fs';
import jsigs from 'jsonld-signatures';
import * as vcLib from '@digitalbazaar/vc';
import {DataIntegrityProof} from '@digitalbazaar/data-integrity';
import {createVerifyCryptosuite} from '@digitalbazaar/eddsa-jcs-2022-cryptosuite';
import * as Ed25519Multikey from '@digitalbazaar/ed25519-multikey';
import {driver as didKeyDriver} from '@digitalbazaar/did-method-key';
import {securityLoader} from '@digitalbazaar/security-document-loader';

const didKey = didKeyDriver();
didKey.use({
  multibaseMultikeyHeader: 'z6Mk',
  fromMultibase: Ed25519Multikey.from
});

const base = securityLoader().build();
async function documentLoader(url) {
  if(url.startsWith('did:key:')) {
    const doc = await didKey.get({url});
    return {contextUrl: null, documentUrl: url, document: doc};
  }
  return base(url);
}

const {purposes: {AssertionProofPurpose}} = jsigs;
const items = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = [];
for(const {label, vc} of items) {
  const suite = new DataIntegrityProof({cryptosuite: createVerifyCryptosuite()});
  const r = await jsigs.verify(structuredClone(vc), {
    suite, purpose: new AssertionProofPurpose(), documentLoader
  });
  const err = r.error?.errors?.[0]?.message || r.error?.message || '';
  const suite2 = new DataIntegrityProof({cryptosuite: createVerifyCryptosuite()});
  const r2 = await vcLib.verifyCredential({credential: structuredClone(vc),
    suite: suite2, documentLoader, checkStatus: undefined});
  const err2 = r2.error?.errors?.[0]?.message || r2.error?.message || '';
  out.push({label, jsigs_verified: r.verified, jsigs_error: err,
    vc_verified: r2.verified, vc_error: err2});
}
console.log(JSON.stringify(out, null, 1));
