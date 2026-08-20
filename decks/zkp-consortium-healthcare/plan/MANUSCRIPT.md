# Slide manuscript

Two paragraphs per slide. The first says what is on the canvas and why that evidence and
not other evidence. The second is what the presenter says while it is up: the history, the
argument underneath, the connection back to an earlier slide, the thing that makes the idea stick.

Written before the deck was rebuilt, and the deck follows it rather than the reverse.

---

## Title

**Canvas.** White field, serif, the full paper title, department and city. Nothing else: no
strapline, no reversed panel, no logo, no date banner. A reversed first slide followed by
forty-six white ones announces that the deck was assembled from a template rather than
written, and the audience registers that before they read a word.

**Spoken.** "This paper argues that healthcare consortia should authenticate people, devices
and institutions with BBS+ signatures rather than zk-SNARK circuits, and it argues it on
cost. I am going to agree with that, build it from the ground up, and then show you that the
design as published cannot satisfy a HIPAA control it is legally required to satisfy. The
last third is a construction that closes that gap." Do not read the title. The title is on
the screen; the audience can read.

---

## Module 0 · The problem

### 1 · Four entity classes, one problem, four different issuers

**Canvas.** Health-zkIDM's own figure of the existing identity model, showing a trusted
third party deploying a registry that every participant authenticates against. Beneath it, a
four-row table: class, issuer, verifier, what is proven, what is withheld. The figure is
published rather than drawn, so it argues against a real system rather than a straw one.

**Spoken.** The two objections to a central registry are not equally interesting. The
technical one, that it concentrates the breach, is on the screen and everyone already
believes it. The organisational one is harder and is the reason this paper exists: there is
no authority that spans a private insurer, a state licensing board and a hospital group, so the central registry is frequently not constructible at all. Walk the
clinician row and leave the others to be read. The column that matters is the last one,
because everything withheld there is the reason a signature over the whole vector is not
enough and a selective-disclosure proof is required.

### 2 · Issued once, verified at every encounter

**Canvas.** The published issuance-and-presentation flow, with a paragraph on the asymmetry
and a paragraph on what the ledger is permitted to hold. A ratio, not a diagram of my own,
because the claim is quantitative.

**Spoken.** Issuance happens once over a credential lifetime measured in years; presentation
happens at every encounter, handover and device poll. That ratio decides the primitive.
Threshold issuance in Section V-F can afford to be expensive precisely because it sits on
the rare side; a presentation proof cannot, and anything that puts cost there pays it
hundreds of times. Then the ledger point, which is a permanence argument rather than a
confidentiality one: encrypted data on a chain is a bet that the cipher outlives the chain,
and for paediatric or genomic records that bet runs fifty years. Nobody has a cipher they
would stake fifty years on.

### 3 · The query is the leak

**Canvas.** Health-zkIDM's authentication sequence diagram, with the leaked tuple written
out as a record, and a closing paragraph naming three harms and the availability failure.

**Spoken.** Be fair to the baseline first: the phone call works, it is legally clean, and
every hospital runs it today. Its failure is that the mechanism *is* the leak. The protocol
emits verifier, subject and timestamp, and it cannot decline to, because the query is how
the answer arrives. Name the harms as instances rather than saying the word privacy: a
competitor infers consultant moonlighting from repeated lookups; an insurer infers a
transfer before it is announced; a pattern of life accumulates against a named clinician in
a log neither party controls. Deliver the availability point last, because it needs no
argument at all: at 03:00 during an outage the issuing institution is a runtime dependency
of the verifying one, and clinicians recognise that instantly.

### 4 · Minimum necessary is a legal requirement that policy cannot retrofit

**Canvas.** Health-zkIDM's security-constraint table beside the two provisions quoted
verbatim, HIPAA 164.502(b) and GDPR Article 5(1)(c), with a closing paragraph on why the
protocol layer is where this has to be solved.

**Spoken.** Quote rather than paraphrase, because a compliance reviewer checks wording.
These are different instruments with different scopes and they coincide on this question,
which is worth saying because people assume GDPR and HIPAA are interchangeable and they are
not. The load-bearing sentence is the last one: no access-control policy layered above the
protocol can un-disclose a value the protocol already transmitted. Authorization matrices
operate after transmission. This is why the fix has to be in the primitive.

### 5 · Entity authentication failure is measured in billions

**Canvas.** A table of charged figures from the June 2025 United States national health care
fraud takedown, with the caveat inside the table rather than in a footnote, then the
lookup-versus-authentication distinction in prose.

**Spoken.** Concede the caveat before anyone raises it: these are charging figures for
alleged and intended loss, not adjudicated recovery. Someone in the room knows that and
answering it first is worth more than the second it costs. The claim survives, because the
mechanism in every scheme was identity rather than cryptography. Nothing was decrypted. The
distinction to land is between a lookup, which confirms a record exists in a directory, and
an authentication, which confirms the presenting party holds something only the legitimate
holder could hold. Eight hundred generated clinician profile pages reaching four hundred
million dollars is what it costs to implement the first and report it as the second, and the
verification step ran and passed the whole time.

### 6 · The healthcare literature protects patients, not providers

**Canvas.** Health-zkIDM Table 1, the comparison of related proposals, at full size with its
identity-authentication and healthcare-scenario columns legible.

**Spoken.** Read one row aloud, not the table, then stay silent while the room reads the
columns. The pattern is that patient-side privacy is well served and provider-side and
institution-side authenticity is not. Then state the boundary of the claim explicitly: this
is a narrow reading supported by this table, and a stronger claim about the whole field
would need a systematic review this talk has not performed. Naming the boundary is cheaper
than defending an overreach, and a reviewer who knows one counterexample is disarmed rather
than provoked.

### 7 · What this talk has to establish

**Canvas.** A three-row table mapping each objective to the evidence it rests on, then the
three objectives as prose. Not a fifteen-item competency grid; that lives in the handout.

**Spoken.** State the third objective and let the first two be read, because the third is the
one they have not heard before. A bullet wall here would be the single clearest tell that
the deck was generated rather than written, and the first version of this deck had exactly
that with a speaker note arguing it was an earned exception. If a note has to argue that a
rule should be broken, the rule is being broken.

---

## Module 1 · Zero knowledge

### 8 · An identification protocol makes the verifier store something derived from the secret

**Canvas.** Boneh and Shoup Figure 18.1, the canonical prover-verifier diagram, with the
consequence in prose beneath.

**Spoken.** Every password check ever built has this shape, and the point is not that the
wire is unencrypted. It is that the verifier must hold something derived from the secret in
order to check anything, and whatever it holds is what breaches, gets subpoenaed, or ends up
in a log. Hashing at rest does not change the picture, because in a password protocol the
plaintext crossed the wire in order to reach the hash function. Then the claim that governs
the next ten slides: a zero-knowledge proof of knowledge changes exactly one thing here. The
verifier ends as convinced as before and holds nothing it could leak. Say "and none of this
is encryption", because in a mixed audience half the room is quietly assuming a clever
cipher is coming.

### 9 · Three properties, defined together because they trade against each other

**Canvas.** Completeness, soundness and zero knowledge as three typeset lines with real
quantifiers, the symbol key directly beneath, and a table of rounds against soundness error
against honest prover cost.

**Spoken.** Three properties on one canvas rather than three canvases, because they are
defined together and separating them costs the comparison. Insist on the word "almost" in
soundness. Students hear "a liar cannot get through" and then cannot understand why anyone
repeats rounds. The error is a real number, it is a design parameter, and the table shows
what buying more of it costs: repetition buys soundness and costs the honest party linearly.
That linear cost is exactly why non-interactive constructions with negligible error in a
single message became commercially interesting.

### 10 · Schnorr's protocol hides the witness behind one fresh random value

**Canvas.** Boneh and Shoup Figure 19.1, the published protocol, with the three moves and
the verification identity typeset beside it.

**Spoken.** Claus-Peter Schnorr patented this in 1989 and the patent expired in 2008, which
is a large part of why the modern signature landscape looks the way it does: Ed25519,
Bitcoin's Taproot upgrade and the BBS+ presentation proof are all Schnorr's three moves
wearing different clothes. The witness appears only inside the sum r plus cx, and because r
is uniform and never revealed, a verifier holding c and z has one equation in two unknowns.
Now the failure, and it is worth pausing on: reuse r across two proofs and the verifier has
two equations in two unknowns, which solve. That is not hypothetical. It is how signing keys
were extracted from the Sony PlayStation 3 and from a series of production ECDSA
implementations, and it is the same arithmetic on this slide.

### 11 · Special soundness makes it a proof of knowledge

**Canvas.** Boneh and Shoup Figure 19.5, a Sigma protocol executing, with the two-transcript
extraction derived in two lines beside it and the key phrase highlighted.

**Spoken.** Do the subtraction out loud; it is two lines and it converts a phrase people
repeat into a mechanism they can reconstruct. Two accepting transcripts on the same
commitment with different challenges give you z1 minus z2 over c1 minus c2, which is the
witness. An extractor that can rewind the prover therefore recovers it, so a prover who
convinces must actually know it. That is the operational content of "proof of knowledge" and
it is routinely skipped in applied talks. Without it, soundness says the statement is true;
with it, soundness says the party in front of you possesses the secret. For authentication
only the second version is worth anything, because the whole question is who is standing
there.

### 12 · The simulator is also the attack on weak Fiat-Shamir

**Canvas.** Boneh and Shoup Figure 20.2, the NIZK simulator, with the correct and incorrect
hash inputs typeset beneath.

**Spoken.** The simulator's only privilege is control over ordering. It picks the challenge
and the response first and solves for the commitment, and people assume it has extra
mathematical power when it has extra scheduling power. Then the turn: the same procedure is
an attack whenever the challenge does not bind the commitment. Hash only the statement and
the challenge is knowable in advance, so a prover runs the simulator and forges a transcript
for anything it likes. This has shipped repeatedly, and there is a 2023 paper cataloguing
it in deployed libraries. The pleasing and slightly unsettling part is that the security
proof and the exploit are the same procedure, distinguished only by who controls the
sequence.

### 13 · Fiat-Shamir removes the live session

**Canvas.** Thaler Figure 5.2, the transformation applied to a three-message protocol, with
the deployability consequence and the random-oracle cost in prose.

**Spoken.** Amos Fiat and Adi Shamir published this in 1986 as a way to turn identification
into signatures, and it is the single step that makes any of this deployable. An interactive
protocol needs both parties online in the same instant, and a hospital verifying a licence
at three in the morning cannot depend on a licensing board being awake. Then be honest about
the cost rather than gliding over it: security moves into the random oracle model, the proof
assumes the hash behaves like a random function, and no concrete hash does. It is accepted
throughout deployed cryptography and it is an assumption, in exactly the same way the
discrete logarithm hardness two slides from now is an assumption. An audience that catches
you eliding that stops trusting the rest of the talk.

### 14 · Circuit proving cost scales with the computation

**Canvas.** Thaler Figure 3, the apples-to-apples comparison of realised proof systems as a
function of computation size: prover time, verifier time and communication on log axes.

**Spoken.** The axes carry the argument and the particular systems do not matter. Prover time
against statement size, rising, for every general-purpose system on the plot. A credential
scheme built on circuits inherits that curve and a consortium that keeps adding schemas
keeps climbing it. Then the fairness clause, because the comparison is not that circuits are
bad: a general-purpose proof system is being asked to do a special-purpose job whose
special-purpose construction is cheaper by orders of magnitude. SNARKs buy arbitrary
predicates over hidden values, which BBS+ alone cannot express, and that trade comes back in
the range-predicate section where the honest answer is to use both.

---

## Module 2 · The algebra

### 15 · The chord rule turns a set of points into a group

**Canvas.** Costello Figure 2.5, the published elliptic curve addition, with the group law
typeset beside it and the forward-backward asymmetry in prose.

**Spoken.** The formulas sit next to the picture on purpose. A student who sees only the
geometry cannot implement and a student who sees only the formulas cannot debug. Draw the
line, take the third intersection, reflect. Closure, associativity, identity and inverses
all hold, so this point set with this rule is a group, and nothing else about the geometry
is ever used again. Then the asymmetry that everything rests on: computing kP costs about
log k doublings, and recovering k has no known algorithm faster than roughly root q. Say
"assumption, heavily attacked since 1985" rather than "secure", because the distinction
matters again when q-SDH turns up and asks for considerably more.

### 16 · Doubling uses the tangent, and doubling is what actually runs

**Canvas.** Costello Figure 2.6 for doubling, with the tangent slope typeset, and Costello
Figure 2.9 showing the actual points on a curve over the field of eleven elements.

**Spoken.** Doubling is the operation that executes in production, because scalar
multiplication is a doubling chain, so if anything gets cut it should not be this. Then the
second figure, which is the one that stops a misconception surviving the whole course: a
deployed curve runs over a finite field, the smooth picture disappears entirely, and the
points scatter across a grid with no visible curve at all. The chord rule survives the
change and the geometry does not. Every smooth-curve figure in every course, including the
one on the previous slide, is a teaching aid for the algebra rather than a depiction of what
the implementation manipulates.

### 17 · G1 and G2 are distinct subgroups of the r-torsion

**Canvas.** Costello Figure 5.3, the r-torsion with each point in a distinct coset, the
pairing signature typeset, and bilinearity stated in all three equal forms.

**Spoken.** This is the slide that stops G1 and G2 being arbitrary labels people memorise.
The r-torsion has a two-dimensional structure, the pairing is defined between two distinct
order-r subgroups, and the reason there are two rather than one is that the pairing is
degenerate within either alone. Then bilinearity, which is the only property used
downstream: two secret scalars hidden inside two curve points reappear as one exponent on a
single field element. Say all three equal forms aloud, because a verifier exploits the
equivalence between them, and every signature check in this talk is that identity applied
twice. If the room takes one line from this module, it is this one.

### 18 · Dropping the isomorphism keeps the signature small

**Canvas.** Costello Figure 4.9 for type-3 pairings and Costello Table 6.1 for the
IETF-recommended curve parameters, with the byte-count consequence in prose.

**Spoken.** Students assume more structure is always better and here it is exactly the
reverse. Deleting the efficiently computable map between the two groups buys a cleaner
hardness assumption and, more usefully here, lets G1 elements stay small: forty-eight bytes
compressed against ninety-six for G2 on BLS12-381. BBS+ puts the signature element in G1 for
that reason, which is why a credential is a hundred and twelve bytes regardless of how many
attributes it covers. Do not quote the byte count without the parameter table, because that
number is load-bearing twice more, in the credential size claim and in the device tiering
argument.

### 19 · A pairing costs 2.638 ms; a field multiplication costs 34 nanoseconds

**Canvas.** The BLS12-381 operation table from ePrint 2023/602 at full size, the ratio
derived on the slide, and a cost breakdown table for a ten-attribute verification.

**Spoken.** Stay silent while the room reads the table. Then one sentence: the last row is
three orders of magnitude above the row above it. Do the division live rather than
presenting the quotient, because the number to remember is not seventy-six thousand, it is
the rule that follows from it: count pairings first, count scalar multiplications second,
ignore everything else. Then the breakdown, where two thirds of the cost is two operations
and the pairing term is constant in the schema size. A forty-attribute schema costs about
seventeen milliseconds because only the linear term moved, and that is the entire reason
schema growth is affordable here and ruinous under a circuit construction.

---

## Module 3 · BBS+

### 20 · The scheme, as the literature writes it

**Canvas.** Tessaro and Zhu Figure 3, the BBS signature scheme box from EUROCRYPT 2023, the
verification identity typeset, and term callouts naming each symbol.

**Spoken.** Using the published notation rather than my own is deliberate, because the
audience will read Tessaro and Zhu, the IETF draft and the W3C cryptosuite next, and a
divergent symbol set costs a translation step at each one. Point at X on the left while
saying "the issuer key is here", because the spoken word and the visual reference have to
land in the same instant. Walk the verification identity once: A to the x plus e is B,
therefore the pairing of A with g2 to the x plus e equals the pairing of B with g2, and the
exponent splits. Then plant the flag: note the shape of one over x plus e. That reciprocal
is what makes threshold issuance a research problem rather than an exercise, and the
audience should meet it as a fact now and as a difficulty later.

### 21 · A new schema costs a hashed string

**Canvas.** The generator derivation typeset, and a five-row table comparing what a new
credential schema costs under a circuit construction against under BBS+.

**Spoken.** Message generators are derived deterministically and offline by every consortium
member from a public string. Nothing secret is created, so nothing has to be destroyed
afterwards and there is no ceremony transcript for a later participant to distrust. If
anyone in the room has sat through a trusted setup ceremony, this is the slide they feel:
Zcash's original ceremony in 2016 involved elaborate physical protocols and air-gapped
machines specifically because the discarded randomness would have allowed undetectable
forgery forever. A hospital adding a device certificate format in 2027 generates no key,
runs no ceremony and redeploys no verifier. Then the concession, because a comparison that
finds no advantage on the other side is not a comparison: BBS+ discloses a chosen subset and
cannot evaluate a predicate over a hidden attribute.

### 22 · Presentation randomises the signature and blinds the hidden attributes

**Canvas.** The published credential-presentation figure, the proof-of-knowledge statement
typeset in full, and the correlation failure in prose.

**Spoken.** The holder never sends the signature. It randomises, blinds, and runs the Sigma
protocol from Figure 19.5 over the result, which means every move on this slide was built in
Module 1 and only the first one is new. Then the failure that randomisation prevents:
presenting the same group element twice makes it a permanent correlation handle, and two
verifiers comparing logs a year apart link the visits without cooperating in real time. This
is the same shape as a tracking cookie and it is worth naming that way. Note that the
disclosed set is chosen at presentation time and not fixed at issuance, so one credential
serves a hospital asking for specialty, a pharmacy asking only for status, and an audit
asking for issuer and expiry.

### 23 · Unforgeability and hiding rest on different assumptions

**Canvas.** Two columns, one tracing unforgeability to q-SDH with the assumption typeset,
one tracing hiding to the commitment and Sigma zero knowledge, with the closing statement
that neither implies the other.

**Spoken.** This is the paragraph a knowledgeable reviewer looks for, and the source paper
gets it right, which is the strongest thing in it. Applied work routinely gestures at one
hardness assumption as though it delivered both properties. It does not. A scheme can be
perfectly unforgeable and leak every hidden attribute, and a scheme can hide perfectly and
be trivially forgeable. Note also that q-SDH is strictly stronger than discrete logarithm:
it hands the adversary a whole polynomial family of hints and still assumes hardness, and a
room that accepted DL without blinking should be told this is a larger ask. The reduction
works by fixing the e values in advance, which makes the simulation perfect because the
adversary never chooses them, and that is the same ordering trick the simulator used in
Module 1.

### 24 · BBS+ is constant-size and needs no setup

**Canvas.** The published comparison table of attribute-based multi-show unlinkable credential
schemes, and the concrete communication and space cost table for keyed-verification systems.

**Spoken.** Camenisch-Lysyanskaya signatures are the oldest of these and are RSA-based, which
means a 2048-bit modulus and substantially larger credentials and proofs; Hyperledger Indy's
anonymous credential stack has historically used them. Pohlig-Schnorr, sorry, Pointcheval-Sanders
signatures are pairing-based and genuinely competitive, and the practical difference is
standardisation momentum rather than asymptotics. Keyed-verification schemes are faster than
all of them and assume the issuer and verifier share a key, which is the honest counterargument
to this whole design: if issuer and verifier are the same organisation, this is more machinery
than the problem needs. The consortium assumption is what rules it out, and that assumption
should be defended rather than assumed when someone challenges it. Then the counterintuitive
result: presentation size grows with what you hide, so revealing more makes the proof smaller
and bandwidth trades directly against privacy.

---

## Module 4 · The system

### 25 · Four schemas, one key pair, and one field that cannot be hidden

**Canvas.** The four attribute vectors as a table with the disclosed subset for each, and the
structural-columns observation in prose.

**Spoken.** Two columns are structural rather than semantic. The identifier is hidden in all
four, because disclosing it restores the correlation handle randomisation exists to remove.
The status-list index is disclosed in all four, because a verifier cannot check revocation
without knowing which entry to read. Anticipate the question that always comes: does the
index identify the holder? It identifies a slot, not a person, and how much it identifies
depends entirely on how many other credentials share the list. It is a real leak with a size
that the consortium controls, and the specification answers it with a population floor two
slides from now.

### 26 · The verifying institution never contacts the issuing one

**Canvas.** Health-zkIDM's registration sequence, with the absent verification-time channel
in prose and an enumeration of what the verifier learns and does not learn.

**Spoken.** Six steps and no arrow between the two institutions at verification time. Point
at the gap rather than at the arrows, because the absence is the architectural claim.
Compare directly with the leak established in Module 0: the tuple was emitted because a
query travelled, and deleting the query deletes the tuple. Say plainly that the privacy
property here comes from an absent network call rather than from a cipher, because that is
the one systems claim most likely to be misremembered as "the data is encrypted". Then read
what the verifier actually learns: a specialty, a status, an expiry, an index, and that some
ledger-registered member signed it. Not a name, not a licence number, not which institution
issued it, not whether this credential has ever been seen before.

### 27 · Revocation asks a question selective disclosure is built to refuse

**Canvas.** The tension stated formally, UPPR's measured witness-generation curve, and a
three-row table of the mechanism families against client cost, unlinkability and
standardisation.

**Spoken.** Set membership needs an identifier; selective disclosure exists to ensure there
is no identifier to have. Every revocation mechanism is a way of paying for that
contradiction and they differ only in the currency. Accumulators are the cryptographically
nicer answer and should be presented as such: the non-membership proof reveals nothing about
which credential it covers and the unlinkability is strong. The objection is operational
rather than mathematical, which is the kind of objection that actually decides deployments.
The witness changes every time anybody else is revoked, the cost is driven by the revocation
population rather than by anything the holder did, and an implanted device cannot subscribe
to an unbounded background workload.

### 28 · A status list is one bit at one index

**Canvas.** UPPR's Bloom cascade figure as the third option, with the size and anonymity-set
arithmetic in prose.

**Spoken.** Nothing about the status list is clever, and that is its advantage. Fetch, index,
done: no witness, no per-holder state, no update, and a client cost that does not grow with
the number of revocations. A hundred thousand credentials compress to about twelve and a
half kilobytes, which is smaller than most logos and is what makes a wallet able to carry
the entire list. That is the offline story, and it survives the outage that broke the query
protocol in Module 0. The weakness is the anonymity set: on a list of forty clinicians the
index is close to an identifier, and the W3C specification sets a minimum of 131,072 entries
for adequate group privacy. That is a population question rather than a cryptographic one,
and it is an argument for the consortium as much as for the mechanism.

### 29 · Unlinkability and abuse reporting are the same parameter

**Canvas.** The published figure arranging identity-tracing mechanisms by the effort an
opening takes, with the tension stated in prose.

**Spoken.** A design that prevents a verifier correlating a holder's presentations also
prevents that verifier from ever connecting a specific presentation to a report of misuse,
because selective disclosure means it never observed enough to identify anything. This is
not a defect in the revocation mechanism; it is the privacy property working exactly as
specified. The source paper names this tension and recommends adding a reporting path, which
is correct and is a recommendation rather than a construction. Turning the parameter toward privacy removes the evidence accountability would need. The rest of this talk argues that the parameter can be split in two, and that
healthcare has a legally mandated instance where splitting it is not optional.

---

## Module 5 · Extensions

### 30 · One issuer key means one administrator can mint anything

**Canvas.** The published client-and-signer-group figure from the threshold BBS+ paper, with
Shamir sharing, distributed key generation and the non-linearity obstacle in prose.

**Spoken.** The failure is not that the cryptography breaks. Every forged credential verifies
perfectly, because it was signed correctly, and that is what makes single-key custody an
architectural problem rather than an implementation one. Shamir published secret sharing in
1979 in a two-page paper, and it is genuinely simple: any t shares determine the polynomial,
any t minus one leave every constant term equally likely, and that guarantee is
information-theoretic rather than computational. Distributed key generation gets you the
public key without the private key ever existing on any machine at any moment, which people
find hard to accept and which is exactly what removes the target. Then the obstacle: the
signing exponent is one over x plus e, and reciprocals of a sum are not the sum of
reciprocals. The arithmetic is schoolroom-level and the protocol that gets around it is not.

### 31 · Threshold issuance costs milliseconds and changes nothing downstream

**Canvas.** The measured runtime figure from ePrint 2023/602 against plain non-threshold
signing, with the invisibility property in prose.

**Spoken.** One request from the client, two rounds among signers, one response. Issuance
happens once per credential, so this cost amortises across every later presentation, which
is the argument for paying it and is the same asymmetry from slide two. The property that makes it deployable: the output verifies under the unchanged
public key with the ordinary verification equation, so no verifier changes, no ledger schema
changes, no holder changes. An institution can move to a committee on a Tuesday and nothing
downstream notices. Say "invisible past the issuer boundary", because that phrase is why
this extension is worth keeping and the range-predicate one is not.

### 32 · Some devices cannot compute a pairing, and delegation is the published answer

**Canvas.** The server-aided anonymous credentials figure from ePrint 2025/513, the published
formalism for exactly this delegation, with the MAC path and the two-link conjunction in
prose.

**Spoken.** An implantable monitor has a usable RAM budget in the single-digit kilobytes and
a BLS12-381 pairing working set in the hundreds. This is not slower; it does not fit, and no
amount of waiting helps. That distinction is what justifies an extra architectural role. The
device authenticates to its gateway with a symmetric MAC keyed at manufacture, which every
microcontroller with a SHA-256 block can compute and most have in silicon, and the
asymmetric work moves to the gateway. The verifier checks both links or rejects, and the
obvious implementation bug is worth naming aloud: a verifier that checked only the second
link would accept any gateway that claimed authority. A compromised gateway therefore forges
only inside its own ward, which is bad and bounded, and bounding it is what the conjunction
buys.

### 33 · The wallet spends 1.31 ms; the secure element spends 69

**Canvas.** The BBS# per-device timing table from ePrint 2025/619 across three smartphones,
with the tier taxonomy as a table.

**Spoken.** Read two rows and let the room find the second one first. Total generation time
is between one and a third and two and a third milliseconds across all three phones.
NONEwithECDSA inside the secure element is eleven, sixty-nine and eleven. The most secure
hardware is the slowest component by a factor of fifty-three, and the anonymous-credential
mathematics is nearly free beside it. Anyone budgeting a deployment on cryptographic cost
alone is wrong by an order of magnitude, because the dominant term is key custody. Then the
correction to the source paper, presented as a correction: BBS# exists because eIDAS 2.0
mandates unlinkability while EU-certified hardware does not support pairing-friendly curves,
and its existence makes the paper's two-way device split out of date for the middle tier.

### 34 · Range predicates need a second proof system

**Canvas.** The Bulletproofs range-proof timing and size tables, with the composition and the
fingerprinting objection in prose.

**Spoken.** Reveal-or-hide cannot express "firmware at least version two point three".
Disclosing the exact build hands the verifier a fingerprint and a vulnerability lookup, and
hiding it makes the policy unenforceable. Composing with a small range circuit over a shared
Pedersen commitment resolves it, and the circuit encodes one comparison so it is fixed in
size regardless of schema. It does not reintroduce the per-schema cost that motivated the
whole design. The fingerprinting objection is what makes this more than a convenience: an
exact firmware string plus a model number narrows a device population sharply and against a
managed fleet approaches an identifier. Then state the trade with a position: this subsection
should be compressed in the paper, because the composition is a known pattern, the citation
is a vendor blog post rather than Campanelli, Fiore and Querol, and no property is proved
about it.

---

## Module 6 · Accountable break-glass

### 35 · Two Required controls that this design cannot satisfy simultaneously

**Canvas.** A table of the three relevant HIPAA controls with their classification and
whether the design satisfies them, then both provisions quoted verbatim.

**Spoken.** The Required versus Addressable distinction is frequently misunderstood outside
compliance teams and it is the whole slide. Addressable means implement it or document why
not; Required means implement it, and there is no third option. The clinical scene is
ordinary: a cardiologist with no psychiatric-records entitlement needs the psychiatric
medication history of an unconscious patient because the interaction is fatal. The access
rule is correct and the override must exist. The first control is satisfiable, because
granting access is easy. The second is not, and it fails structurally rather than through
oversight: unlinkable presentation means the verifier never learned who authenticated, so
there is no evidence to log. The protocol guarantees the absence of exactly the record the
regulation requires.

### 36 · Both obvious fixes destroy something the design already bought

**Canvas.** The published identity-tracing complexity figure, with both naive fixes analysed
in prose.

**Spoken.** Revealing identity on emergency makes the choice of mode a signal visible to the
verifier, and a clinician who invokes the override becomes permanently identifiable on a
record saying they used it. The documented consequence is a chilling effect on a control
whose entire purpose is to be used without hesitation: clinicians avoid the override because
invoking it invites investigation, and patients are harmed by the delay. There is clinical
literature on this. Appointing a single trusted opener reintroduces exactly the shape that
was removed from issuance three slides ago, and it is worse there, because abusing it needs
no forgery at all. Moving a single point of failure from issuance to audit is a relocation
rather than a fix, and the symmetry with the threshold argument is why this belongs in this
paper and not in a generic one.

### 37 · The nearest published work opens credentials, but an authority starts it

**Canvas.** PAPR's issuance, showing and privacy-revocation protocol figure from ePrint
2023/137.

**Spoken.** Cite PAPR generously rather than minimally, because a reviewer who knows it will
check whether it was read or merely listed. An appointed authority requests deanonymisation
on a public bulletin board, so mass surveillance becomes visible to auditors, and that is a
genuinely good idea. What it does not do is model an emergency the holder invokes, at
presentation time, in order to obtain elevated access, and it is not tied to a disclosure
policy. The delta is narrow and specific and should be stated that way rather than as a
dismissal.

### 38 · Nothing published conditions the opening on a holder-invoked emergency

**Canvas.** A five-row table of prior work against what it provides against why it is not
this, with the search boundary stated in prose.

**Spoken.** Read the last column only. Then state what was searched and what was not: IACR
ePrint, arXiv and the applied security literature, but not exhaustively JAMIA or IEEE JBHI,
which is where a counterexample is most likely to sit. Stating that boundary is not modesty;
it is what protects the contribution from a reviewer who knows one paper the search missed.
The word "first" does not appear anywhere in this talk and should not appear in the paper
either until the health-informatics search is done.

### 39 · Only the emergency path carries a sealed identity

**Canvas.** The published credential-management-and-revocation protocol figure as the
structural analogue, with the three objects of the emergency presentation in prose.

**Spoken.** Start with the property that decides whether anyone will adopt this: the normal
path is byte-identical to what was built in Module 3, and pays nothing. Any scheme that
taxes every presentation to support a rare one is rejected on cost, and rightly. The
emergency path carries three objects: the ordinary disclosure proof, a verifiable encryption
of the identifier under the audit committee's threshold key, and a linking proof that the
sealed value is the same one the first proof vouches for. Verifiable is the load-bearing
word: anyone can encrypt garbage under a public key, and a plain ciphertext proves nothing,
so verifiability is what makes the escrow an audit record rather than a gesture. Without the
linking proof the holder could seal a colleague's identifier or random bytes.

### 40 · Exceeding the rate limit deanonymises the holder with no authority involved

**Canvas.** The published rate-limiting extension figure from the keyed-verification
credential literature, the polynomial typeset, and the abuse pattern in prose.

**Spoken.** This is Shamir sharing from slide thirty with the roles inverted. There,
recovering the secret was the feature and the committee did it deliberately; here it is the
penalty and it happens automatically. Below the threshold the published shares are
information-theoretically independent of the secret, which is the one-time-pad kind of
guarantee rather than the q-SDH kind, and that distinction is worth insisting on. At one
above, anyone interpolates. The coefficients derive from the holder's own key rather than
being chosen freshly, which stops the obvious evasion, and the verifier's nonce picks the
abscissa, which stops the second one. Then the domain fact that makes it work: break-glass
abuse in reported cases is repeated access to the records of celebrities, coworkers and
family, and repetition is a signal arithmetic can act on. Five per day is clinically generous
and fatal to snooping, and unlike every deployed control it is not a setting an administrator
can be talked into disabling.

### 41 · Four properties, and P1 is the load-bearing one

**Canvas.** The four properties as prose propositions, then a table mapping each to what it
holds against and what it follows from.

**Spoken.** P1 is the claim a reviewer will test hardest because it would be catastrophic if
false, so state the mechanism rather than the property: for a normal presentation there is
literally no ciphertext, so there is nothing for a committee to hold. The audit committee
gains nothing at all on ordinary traffic, and that separation is the whole result. P4 is the
non-obvious one and is what distinguishes this from deanonymising a person outright: opening
one event reveals nothing about that holder's other presentations. P1 and P2 rest on
different assumptions and need separate proofs, for exactly the reason unforgeability and
hiding did in Module 3, and applying the same discipline to the contribution is what makes
it credible.

### 42 · Where this is exposed, stated before a reviewer states it

**Canvas.** A five-row table of exposure against severity against mitigation, with the
unmeasured quantity named in prose.

**Spoken.** Ending the module on weaknesses rather than on the contribution is what makes it
a result and not a pitch. Camenisch-Shoup verifiable encryption is Paillier-based and heavy,
and delta has not been measured; if it turns out to be four hundred milliseconds that is
still fine for an emergency path, but it has to be reported rather than buried. The lockout
objection is the one a clinician raises and it is correct: a mass-casualty event with twelve
genuine overrides deanonymises at the sixth, and the failure mode is a false provider lockout
that harms patients. Concede it and show the escape hatch rather than defending the
parameter, because a cryptographic control that can delay care during a bus crash is not
deployable whatever its security properties. The collusion row looks like a weakness and is
actually the specification being met.

---

## Module 7 · The paper as it stands

### 43 · Reference 23 is Shamir 1979, where reference 24 is meant

**Canvas.** The claim in prose with a four-row citation table showing each reference, its
in-body count, and what it should be.

**Spoken.** Deliver this first because it is the cheapest to act on and the easiest for a
reviewer to find. The text correctly identifies that the signing exponent is not linear,
which is the hard part of the problem, and then cites a 1979 paper about polynomial
interpolation. A reviewer follows the pointer, lands on secret sharing, and concludes the
difficulty was raised and dropped. Reference 24 is present in the list and never cited in
the body, which is consistent with a transposition rather than a missing source, and that
makes it a twenty-second fix.

### 44 · The notebook adds coordinates and calls it a curve

**Canvas.** Seven lines of the mock implementation beside Costello's real addition figure,
with the specific defects in prose.

**Spoken.** This slide is only readable because the audience has now seen what point addition
actually is, which is why the critique comes last rather than first. The class adds
x-coordinates and y-coordinates as plain integers; the pairing returns a formatted string;
the random function returns about thirty bits against a stated modulus that is neither prime
nor a curve order. Every millisecond in the notebook's plots is Python integer arithmetic.
Then give the fix rather than only the fault: the experimental design is sound, the IETF BBS
draft ships test vectors, and a single known-answer assertion against a real vector kills a
mock immediately regardless of how complete its interface looks.

### 45 · The circom prototype holds the only honest measurement

**Canvas.** The measured Groth16-over-Poseidon numbers as a table, with the ancestor of the
contribution and the target quantity in prose.

**Spoken.** This is a reproducible circuit-based baseline and it is the correct reference
point for the linking circuit's cost. The prototype also contains an ancestor of the
contribution: an emergency audit tag that is zero in normal mode and a Poseidon hash of the
secret and the context otherwise. The instinct was right and the construction insufficient,
and saying why is worth a paragraph in the paper: a deterministic hash cannot be opened by
the board without a dictionary attack, and it is linkable across any two sessions sharing a
context. Verifiable encryption with threshold opening is the correct upgrade. The evaluation
has to produce one number, and naming it as unmeasured is what separates a design from a
claim.

### 46 · Two contributions instead of five

**Canvas.** A four-row table of section against recommendation against reason, with the
confidence statement in prose.

**Spoken.** A paper carrying five one-paragraph extensions reads as a list and reviewers say
so. Two contributions each carrying a construction, a security argument and a measurement
read as a paper. Break-glass reuses the shared-commitment trick from the range-predicate
subsection, so cutting that subsection loses the paragraph and not the idea. Then state
confidence explicitly, which is a habit worth having in public: that the gap is real and
specific to healthcare, high. That nobody has published it, moderate to high, pending the
health-informatics search. That adding this as a fourth one-paragraph subsection would be
worse than not adding it at all, high. End on the citation fix, because it costs twenty
seconds and removes the fastest available objection.
