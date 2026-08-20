pragma circom 2.1.5;

include "node_modules/circomlib/circuits/poseidon.circom";

template UPPRCredential() {
    signal input providerSecret;
    signal input contextHash;
    signal input epoch;
    signal input emergencyMode;

    signal output identityCommitment;
    signal output vrfToken;
    signal output emergencyAuditTag;

    emergencyMode * (emergencyMode - 1) === 0;

    component identityHasher = Poseidon(2);
    identityHasher.inputs[0] <== contextHash;
    identityHasher.inputs[1] <== providerSecret;
    identityCommitment <== identityHasher.out;

    component vrfHasher = Poseidon(2);
    vrfHasher.inputs[0] <== providerSecret;
    vrfHasher.inputs[1] <== epoch;
    vrfToken <== vrfHasher.out;

    component emergencyHasher = Poseidon(2);
    emergencyHasher.inputs[0] <== providerSecret;
    emergencyHasher.inputs[1] <== contextHash;

    emergencyAuditTag <== emergencyMode * emergencyHasher.out;
}

component main {public [contextHash, epoch, emergencyMode]} = UPPRCredential();
