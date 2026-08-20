# Four schemas, one key pair, and one field that cannot be hidden

| Class | Attribute vector | Disclosed by default |
|---|---|---|
| Patient | DID, plan ID, coverage status, plan tier, expiry, status-index | coverage status, expiry, status-index |
| Clinician | DID, licence no., specialty, licence status, issuer DID, expiry, status-index | specialty, licence status, expiry, status-index |
| Device | DID, serial no., model class, firmware version, certification status, owner DID, status-index | model class, firmware version, certification status, status-index |
| Institution | DID, legal ID, membership status, membership tier, accreditation date, status-index | membership status, membership tier, status-index |

<p>Two columns are structural. The identifier is hidden in all four, because disclosing it
restores the correlation handle randomisation removes. The status-list index is disclosed in
all four, because a non-revocation check needs to know which entry to read.</p>

<!--
SPOKEN, not on the slide: the forced index disclosure is a real leak with a bounded
size. The index names a slot, not a person, and how much it identifies depends on how
many credentials share the list. The specification answers with a population floor.

Anticipate the obvious objection: does the index identify the holder? It identifies a slot,
and the anonymity set is the list length. It is a parameter, not a flaw, and it is one the
consortium controls.
-->

---

# The verifying institution never contacts the issuing one

<div class="fig-full"><img src="/figs/reg-seq.png" alt=""/></div>

<div class="fig-note-under">
    <p>Issuance registers the issuer's public key on the ledger and signs the holder's
    attribute vector. It happens once, ahead of any verification, and it is the only point
    at which the two institutions interact.</p>
    <p>At presentation time the verifier reads the issuer key and the status-list segment
    from the ledger. There is no message to the issuing institution, so there is no
    metadata for it to observe.</p>
  </div>

<p>Compare the leak established in Module 0. The tuple
<span class="k-mono">(verifier, subject, timestamp)</span> was emitted because a query
travelled between institutions. Deleting the query deletes the tuple. The privacy property
here comes from an absent network call rather than from a cipher, which is worth saying
plainly because it is the one architectural claim most likely to be misremembered as
"the data is encrypted".</p>


<div class="refs">Health-zkIDM, Fig. 4: registration sequence.</div>

<!--
SPOKEN, not on the slide:
What Hospital B learns: a specialty, a licence status, an expiry date, a status-list
 index, and that some ledger-registered member signed it. What it does not learn: th
e clinician's name, licence number, issuing institution, or whether this is the firs
t presentation it has ever seen from this credential.

The last paragraph is the checkpoint answer written out. Ask the question first, take
answers, then advance. It is the clearest demonstration of what selective disclosure buys.
-->

---

# Revocation asks a question that selective disclosure is built to refuse


<div class="fig-full"><img src="/figs/uppr-artifact-time.png" alt=""/></div>

<div class="fig-note-under">
    <p><b>Accumulators</b> pay in client computation. A non-membership witness proves the
    credential is not accumulated, revealing nothing about which credential it is, and the
    unlinkability is strong.</p>
    <p>The witness changes every time anybody else is revoked. The cost is driven by the
    revocation population, not by anything the holder did, so it is unbounded from the
    holder's point of view. An implanted device cannot subscribe to that workload.</p>
  </div>

| Mechanism | Client cost per check | Unlinkability | Standardisation |
|---|---|---|---|
| Accumulator | witness generation and update per revocation event | strong | no single dominant standard |
| Bitstring status list | fetch and index a bit, near zero | weaker on small lists | W3C Recommendation, May 2025 |
| Bloom filter cascade | membership test per layer | strong | research construction |

<div class="refs">Rometsch et al., <i>UPPR: Universal Privacy-Preserving Revocation</i>, IACR ePrint 2025/1919, Fig. 2: revocation artifact generation time.</div>

<!--
SPOKEN, not on the slide:
Checking revocation is set membership: is this credential on the list? Set membershi
p needs an identifier. Selective disclosure exists to ensure there is no identifier 
to have. Every revocation mechanism is therefore a way of paying for that contradict
ion, and the three families differ only in the currency.

Frame these as three payment plans rather than three mechanisms. Accumulators are the
cryptographically nicer answer and the operationally worse one, and that ordering is what
decides real deployments.
-->

---

# A status list is one bit at one index

<div class="fig-row">
  <figure><img src="/figs/bloom-cascade.png" alt=""/></figure>
  <div class="fig-note">
    <p>The status list requires no witness, no per-holder state and no update on the client.
    Its cost does not grow with the number of revocations, which is what makes offline
    checking viable and survives the outage that broke the query protocol.</p>
    <p>Its weakness is the anonymity set. On a list of forty clinicians the index is close
    to an identifier; the W3C specification sets a minimum of 131,072 entries for adequate
    group privacy.</p>
  </div>
</div>

<p>A multi-institution consortium covering patients, clinicians and devices meets that floor
comfortably. A single rural clinic issuing forty credentials does not, and should either
join a shared list or accept that the index is identifying. This is a population question
rather than a cryptographic one, and it is an argument for the consortium as much as for
the mechanism.</p>

<p>The design adopts the status list as primary and documents the accumulator as the
alternative where a future deployment needs the stronger unlinkability and can afford the
client cost. Each issuer maintains its own list, signable with the same cryptosuite already
in use, so no second unrelated primitive enters the system.</p>

<div class="refs">UPPR, Fig. 1: generation of a three-layer Bloom filter cascade, the third option.</div>

<!--
12.5 kB for 100,000 credentials is smaller than most logos. That is what makes the wallet
able to carry the whole list, which is the offline story.
-->

---

# Unlinkability and abuse reporting are the same parameter

<div class="fig-row withtable">
  <figure><img src="/figs/tracing-types.png" alt=""/></figure>
  <div class="fig-note">
    <p>Identity tracing arranged by how much work an opening takes. Every mechanism on the
    scale buys accountability by giving something back on the privacy side.</p>
    <p>The question this talk asks is whether the two ends can be separated by
    <i>condition</i> rather than traded off by degree.</p>
  </div>
</div>

<p>A status-list design that prevents a verifier correlating a holder's presentations also
prevents that verifier from ever connecting a specific presentation to a report of misuse.
Selective disclosure means the verifier never observed enough of the credential to identify
it, so when a complaint arrives there is nothing to investigate with.</p>

<p>This is not a defect in the revocation mechanism. It is a consequence of the privacy
property working as specified, and it appears in the source paper as an acknowledged
tension with a recommendation to add an abuse-reporting path. The recommendation is
correct and it is not a construction.</p>

<!--
SPOKEN, not on the slide:
Turning the parameter toward privacy removes the evidence accountability would need. The remainder of this talk arg
ues that the parameter can be split in two, unlinkable in the normal path, attributabl
e in a defined exceptional path, and that healthcare has a legally mandated instance w
here the split is not optional.

This is the hinge into the contribution and it is the sharpest observation in the source
paper. Deliver it as a logical relationship, not as a measurement, and do not put a dial
on the slide.
-->
