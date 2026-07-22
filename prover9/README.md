# prover9/ — ATP encodings (inputs only)

Encodings for the Prover9 experiments of manuscript §7, including the
`auto_denials` pitfall calibration (`microstudy/`, see MANIFEST.json there).
Raw solver outputs are excluded (regenerable; ~1 GB). Build LADR/Prover9
separately (https://www.cs.unm.edu/~mccune/prover9/). Every production microstudy input already contains the pitfall fix:
`clear(auto_denials). assign(max_proofs,1).` The `microstudy/pitfall-evidence/`
directory deliberately contains an UNFIXED control input demonstrating the
pitfall (see its README).
