"""Known causes/etiology for common COSMIC single-base-substitution (SBS) signatures.

Not exhaustive -- covers the signatures most likely to show up in a first analysis.
Source: COSMIC Mutational Signatures catalogue (https://cancer.sanger.ac.uk/signatures/).
"""

SIGNATURE_ETIOLOGY = {
    "SBS1": "Spontaneous deamination of 5-methylcytosine -- accumulates steadily with age (a 'molecular clock').",
    "SBS2": "APOBEC cytidine deaminase activity -- often co-occurs with SBS13.",
    "SBS3": "Defective homologous recombination DNA repair, classically BRCA1/BRCA2 deficiency.",
    "SBS4": "Tobacco smoking -- direct DNA damage from smoking-related mutagens, strongest in lung cancers.",
    "SBS6": "Defective DNA mismatch repair (associated with microsatellite instability).",
    "SBS7a": "Ultraviolet (UV) light exposure -- classic skin cancer signature.",
    "SBS7b": "Ultraviolet (UV) light exposure -- classic skin cancer signature (related to SBS7a).",
    "SBS7c": "Ultraviolet (UV) light exposure -- classic skin cancer signature (related to SBS7a).",
    "SBS7d": "Ultraviolet (UV) light exposure -- classic skin cancer signature (related to SBS7a).",
    "SBS10a": "Defective DNA polymerase epsilon proofreading (POLE mutations) -- very high mutation burden.",
    "SBS10b": "Defective DNA polymerase epsilon proofreading (POLE mutations) -- very high mutation burden.",
    "SBS13": "APOBEC cytidine deaminase activity -- often co-occurs with SBS2.",
    "SBS15": "Defective DNA mismatch repair.",
    "SBS20": "Defective DNA mismatch repair combined with POLD1 mutations.",
    "SBS21": "Defective DNA mismatch repair (associated with microsatellite instability).",
    "SBS26": "Defective DNA mismatch repair.",
    "SBS29": "Tobacco chewing.",
    "SBS40": "Unknown etiology; correlates with patient age in some cancer types.",
}


def explain_signature(signature_id):
    etiology = SIGNATURE_ETIOLOGY.get(signature_id)
    if etiology is None:
        return f"{signature_id}: etiology not in the local reference table (check the COSMIC catalogue directly)."
    return f"{signature_id}: {etiology}"


def narrate_sample_signatures(sample_id, signature_contributions):
    """signature_contributions: dict {signature_id: proportion_of_mutations (0-1)}.
    Returns a plain-English paragraph about what likely caused this sample's mutations.
    """
    ranked = sorted(signature_contributions.items(), key=lambda kv: kv[1], reverse=True)
    lines = [f"Sample {sample_id}:"]
    for sig_id, proportion in ranked:
        if proportion < 0.05:
            continue  # skip negligible contributions
        lines.append(f"  - {proportion:.0%} of mutations attributed to {explain_signature(sig_id)}")
    return "\n".join(lines)
